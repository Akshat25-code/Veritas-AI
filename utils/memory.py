class Memory:
    def __init__(self):
        self.history = []

    def add_interaction(self, query, report):
        self.history.append({
            "query": query,
            "report": report
        })

    def get_context(self):
        """
        Returns a summary of the conversation history.
        """
        if not self.history:
            return "No previous context."
        
        context = "Previous interactions:\n"
        for item in self.history[-3:]: # Keep last 3 for context window
            context += f"- User asked: {item['query']}\n"
        return context
