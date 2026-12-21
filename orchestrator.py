import uuid
from typing import List, Optional

from observability.logger import EventLogger
from observability.tracing import span
import json
from agents.detective import DetectiveAgent
from agents.skeptic import SkepticAgent
from agents.judge import JudgeAgent
from agents.specialist_router import GLOBAL_SPECIALIST_ROUTER
from agents.specialist_agent import SpecialistAgent
from agents.deconstructor import ClaimDeconstructor
from agents.nli_classifier import NLIStanceClassifier
from utils.memory import Memory
from memory.long_term import add_investigation, find_similar
from observability.metrics import record_investigation
from utils.timeouts import with_timeout


class Orchestrator:
    """Pipeline orchestrator for Tattvya AI multi-agent investigation."""

    def __init__(self):
        self.memory = Memory()

    def run(self, query: str, api_key: Optional[str] = None, stage_timeout: Optional[float] = 25.0):
        investigation_id = str(uuid.uuid4())
        logger = EventLogger({"investigation_id": investigation_id, "agent": "orchestrator"})

        # Step 0: Atomic Proposition Deconstruction
        deconstructor = ClaimDeconstructor(api_key=api_key)
        propositions = deconstructor.deconstruct(query)

        det = DetectiveAgent()
        skp = SkepticAgent(api_key=api_key)
        jud = JudgeAgent(api_key=api_key, investigation_id=investigation_id)

        # Detective (with timeout + fallback)
        def _detect():
            return det.run(query)
        def _detect_fallback():
            # Build a minimal report from fallback data
            items = det.get_fallback_data(query)
            report = "### 🕵️ Detective's Deep Search Report (fallback)\n\n"
            report += f"**Search Query:** {query}\n\n"
            for i, res in enumerate(items[:3]):
                title = res.get('title','Unknown')
                link = res.get('href','#')
                snippet = res.get('body','')
                report += f"#### Source {i+1}: [{title}]({link})\n"
                report += f"**Snippet:** {snippet}\n\n"
            return report
        with span("detective.run", investigation_id=investigation_id):
            with logger.timed("detective.run"):
                detective_report = with_timeout(_detect, timeout=stage_timeout, fallback=_detect_fallback)

        # Dynamic Specialist Swarm (agency-agents)
        specialist_personas = GLOBAL_SPECIALIST_ROUTER.select_specialists(query, max_agents=2)
        specialist_critiques = []
        for persona in specialist_personas:
            s_agent = SpecialistAgent(persona, api_key=api_key)
            def _eval():
                return s_agent.evaluate(query, detective_report)
            def _eval_fb():
                return s_agent._build_deterministic_fallback(query, detective_report)
            stem = getattr(persona.file_path, "stem", "specialist")
            with span(f"specialist.{stem}", investigation_id=investigation_id):
                with logger.timed(f"specialist.{stem}"):
                    c = with_timeout(_eval, timeout=stage_timeout, fallback=_eval_fb)
                    specialist_critiques.append(c)

        # Memory context
        self.memory.add_interaction(query, detective_report)
        memory_context = self.memory.get_context()

        # Build augmented report for skeptic
        augmented_report = detective_report
        if specialist_critiques:
            augmented_report += "\n\n### 🎓 Domain Specialist Critiques:\n"
            for sc in specialist_critiques:
                name = sc.get("specialist_name", "Specialist")
                domain = sc.get("domain", "")
                assessment = sc.get("assessment", "")
                stance = sc.get("recommended_stance", "neutral")
                augmented_report += f"- **{name} ({domain})**: {assessment} (Stance: {stance})\n"

        # Skeptic (with timeout + fallback)
        def _skeptic():
            return skp.run(augmented_report)
        def _skeptic_fallback():
            return "{\n  \"summary\": \"Timed out generating critique.\",\n  \"biases\": [],\n  \"fallacies\": [],\n  \"missing_context\": [],\n  \"source_reliability\": [],\n  \"coverage_score\": 0,\n  \"schema_version\": \"1.0\"\n}"
        with span("skeptic.run", investigation_id=investigation_id):
            with logger.timed("skeptic.run"):
                skeptic_critique = with_timeout(_skeptic, timeout=stage_timeout, fallback=_skeptic_fallback)

        # Natural Language Inference (NLI) Stance Classification
        nli_classifier = NLIStanceClassifier(api_key=api_key)
        def _nli():
            return nli_classifier.build_stance_matrix(propositions, detective_report)
        def _nli_fb():
            return nli_classifier._heuristic_matrix(propositions, nli_classifier._parse_report(detective_report))
        with span("nli.stance", investigation_id=investigation_id):
            with logger.timed("nli.stance"):
                nli_matrix = with_timeout(_nli, timeout=stage_timeout, fallback=_nli_fb)

        # Judge (with timeout + fallback)
        def _judge():
            return jud.run(
                query,
                detective_report,
                skeptic_critique,
                memory_context,
                investigation_id,
                propositions=propositions,
                nli_matrix=nli_matrix
            )
        def _judge_fallback():
            return json.dumps({
                "verdict": "Unable to produce a structured verdict within time limit.",
                "truth_score": 50,
                "bias_radar": {"political": 0, "emotional": 0, "corporate": 0},
                "confidence_score": 30,
                "sources_tier": [],
                "atomic_propositions": propositions,
                "nli_matrix": nli_matrix,
                "eli5": "We ran out of time.",
                "related_queries": ["Try again", "Use fewer sources", "Check network"],
                "schema_version": "1.0",
                "investigation_id": investigation_id,
                "errors": ["judge_timeout"]
            })
        with span("judge.run", investigation_id=investigation_id):
            with logger.timed("judge.run"):
                verdict_json = with_timeout(_judge, timeout=stage_timeout, fallback=_judge_fallback)
        parsed_verdict = None
        try:
            parsed_verdict = json.loads(verdict_json) if isinstance(verdict_json, str) else verdict_json
            if isinstance(parsed_verdict, dict):
                parsed_verdict.setdefault("atomic_propositions", propositions)
                parsed_verdict.setdefault("nli_matrix", nli_matrix)
        except Exception:
            parsed_verdict = None

        # Try Devil's Advocate and re-judge if uncertainty flagged
        try:
            verdict_text = parsed_verdict.get("verdict", "") if isinstance(parsed_verdict, dict) else str(verdict_json)
            def _adv():
                return jud.play_devils_advocate(query, verdict_text)
            def _adv_fallback():
                return {"counter_argument": "Advocate timed out.", "uncertainty_flag": False, "reason": "advocate_timeout"}
            with span("advocate.run", investigation_id=investigation_id):
                advocate_result = with_timeout(_adv, timeout=stage_timeout, fallback=_adv_fallback)
        except Exception:
            advocate_result = {"counter_argument": "Advocate unavailable.", "uncertainty_flag": False, "reason": "error"}

        # If advocate indicates uncertainty, re-run judge with advocate included
        if isinstance(advocate_result, dict) and advocate_result.get("uncertainty_flag"):
            logger.log("info", "advocate.uncertainty_detected", reason=advocate_result.get("reason"))
            # augment skeptic_critique with advocate counterpoints for re-judge
            augmented_critique = skeptic_critique + "\n\nDevil's Advocate:\n" + advocate_result.get("counter_argument", "")
            with span("judge.rerun", investigation_id=investigation_id):
                with logger.timed("judge.rerun"):
                    verdict_json = jud.run(
                        query,
                        detective_report,
                        augmented_critique,
                        memory_context,
                        investigation_id,
                        propositions=propositions,
                        nli_matrix=nli_matrix
                    )
            try:
                parsed_verdict = json.loads(verdict_json) if isinstance(verdict_json, str) else verdict_json
                if isinstance(parsed_verdict, dict):
                    parsed_verdict.setdefault("atomic_propositions", propositions)
                    parsed_verdict.setdefault("nli_matrix", nli_matrix)
            except Exception:
                parsed_verdict = None

        # Persist to long-term memory and metrics (best-effort)
        try:
            if isinstance(parsed_verdict, dict):
                add_investigation(query, parsed_verdict.get("verdict", ""), int(parsed_verdict.get("truth_score", 50)), investigation_id)
                record_investigation(int(parsed_verdict.get("truth_score", 50)))
        except Exception:
            pass

        # Find related past investigations
        related = find_similar(query)

        logger.log("info", "orchestrator.done")
        return {
            "investigation_id": investigation_id,
            "propositions": propositions,
            "nli_matrix": nli_matrix,
            "detective_report": detective_report,
            "specialists": specialist_critiques,
            "skeptic_critique": skeptic_critique,
            "verdict_json": verdict_json,
            "verdict": parsed_verdict,
            "advocate": advocate_result,
            "related": related,
        }


if __name__ == "__main__":
    orch = Orchestrator()
    result = orch.run("Is the Earth flat?")
    print(result["verdict_json"])  # JSON string
