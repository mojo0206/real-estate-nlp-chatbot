
from search_engine import DocumentSearch


class ResponseGenerator:

    def __init__(self):
        self.search_engine = DocumentSearch()

    def generate_response(self, query):

        results = self.search_engine.search(query, top_k=3)

        # Case 1: Completely unrelated question
        if self.search_engine.last_search_status == "out_of_domain":

            return {
                "answer": (
                    "Sorry, I'm designed to assist with real-estate "
                    "website-related queries. I can't help with that "
                    "particular topic, but I'd be happy to help you with "
                    "property listings, account-related queries, or "
                    "website services."
                ),
                "source": None,
                "similarity": 0,
                "relevance_score": 0,
                "ranking_score": 0
            }

        # Case 2: Related question, but no answer in the manuals
        if not results:

            return {
                "answer": (
                    "I couldn't find information about this in the "
                    "available website manuals. Please try another "
                    "real-estate-related question."
                ),
                "source": None,
                "similarity": 0,
                "relevance_score": 0,
                "ranking_score": 0
            }

        # Case 3: Relevant information found
        best_result = results[0]

        return {
            "answer": best_result["text"],
            "source": best_result["source"],
            "similarity": round(best_result["semantic_score"], 3),
            "relevance_score": round(best_result["tfidf_score"], 3),
            "ranking_score": round(best_result["score"], 3)
        }


if __name__ == "__main__":

    chatbot = ResponseGenerator()

    print("\nDocument-based chatbot is ready!")
    print("Type 'exit' to stop.")

    while True:

        query = input("\nYou: ")

        if query.lower() in ["exit", "quit", "bye"]:
            print("Chatbot: Goodbye!")
            break

        response = chatbot.generate_response(query)

        print("\nChatbot:", response["answer"])

        if response["source"]:
            print("Source:", response["source"])
            print("Semantic Score:", response["similarity"])
            print("TF-IDF Score:", response["relevance_score"])
            print("Ranking Score:", response["ranking_score"])
