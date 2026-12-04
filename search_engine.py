
import re
import spacy

from sentence_transformers import SentenceTransformer, util
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from text_processor import process_documents


class DocumentSearch:

    # These are initial thresholds. We'll validate them with real questions.
    DOMAIN_THRESHOLD = 0.25
    SEMANTIC_THRESHOLD = 0.30
    TFIDF_THRESHOLD = 0.18

    def __init__(self):

        print("Loading spaCy NLP model...")
        self.nlp = spacy.load("en_core_web_sm")

        print("Loading Sentence Transformer...")
        self.semantic_model = SentenceTransformer("all-MiniLM-L6-v2")

        print("Loading documents...")
        self.chunks = process_documents()

        self.last_search_status = "not_found"

        if not self.chunks:
            self.tfidf_matrix = None
            self.chunk_embeddings = None
            print("No document chunks available.")
            return

        # Prepare document text
        self.chunk_texts = [
            self.preprocess(chunk["text"])
            for chunk in self.chunks
        ]

        # TF-IDF representation
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words="english",
            sublinear_tf=True,
            token_pattern=r"(?u)\b\w+\b"
        )

        self.tfidf_matrix = self.vectorizer.fit_transform(
            self.chunk_texts
        )

        # Semantic representation
        print("Generating semantic embeddings...")

        self.chunk_embeddings = self.semantic_model.encode(
            [chunk["text"] for chunk in self.chunks],
            convert_to_tensor=True,
            normalize_embeddings=True
        )

        print("Search engine is ready!")

    def preprocess(self, text):

        doc = self.nlp(text.lower())

        tokens = [
            token.lemma_
            for token in doc
            if not token.is_stop
            and not token.is_punct
            and not token.is_space
        ]

        return " ".join(tokens)

    def get_question_keywords(self, query):

        return set(
            re.findall(r"\b[a-z0-9]+\b", query.lower())
        )

    def calculate_keyword_boost(self, query, chunk):

        query_words = self.get_question_keywords(query)
        chunk_words = self.get_question_keywords(chunk["text"])

        keyword_groups = {
            "photo": {"photo", "photos", "image", "images", "picture", "pictures"},
            "upload": {"upload", "add", "adding"},
            "edit": {"edit", "editing", "update", "updating", "modify"},
            "post": {"post", "posting", "publish", "listing"},
            "package": {"package", "packages", "plan"},
            "validity": {"validity", "valid", "expiry", "expire", "expiration"},
            "property": {"property", "properties"}
        }

        boost = 0.0

        for group in keyword_groups.values():
            if query_words.intersection(group) and chunk_words.intersection(group):
                boost += 0.04

        return boost

    def calculate_instruction_boost(self, query, chunk):

        query = query.lower()
        content = chunk["text"].lower()

        boost = 0.0

        if "validity" in query or "expiry" in query:
            if "validity" in content and "my orders" in content:
                boost += 0.15

        if any(word in query for word in [
            "photo", "photos", "image", "images", "picture", "pictures"
        ]):
            if any(word in content for word in ["upload", "adding", "add"]):
                boost += 0.10

        return boost

    def detect_source(self, query):

        query = query.lower()

        source_keywords = {
            "magicbricks": "Magicbricks_NLP_Test_Manual",
            "housing.com": "Housing_com_NLP_Test_Manual",
            "housing": "Housing_com_NLP_Test_Manual",
            "99acres": "99acres_NLP_Test_Manual"
        }

        for keyword, source_name in source_keywords.items():
            if keyword in query:
                return source_name

        return None

    def search(self, query, top_k=3):

        self.last_search_status = "not_found"

        if self.tfidf_matrix is None or self.chunk_embeddings is None:
            return []

        processed_query = self.preprocess(query)

        if not processed_query.strip():
            self.last_search_status = "out_of_domain"
            return []

        # Create both query representations
        query_vector = self.vectorizer.transform([processed_query])

        tfidf_scores = cosine_similarity(
            query_vector,
            self.tfidf_matrix
        ).flatten()

        query_embedding = self.semantic_model.encode(
            query,
            convert_to_tensor=True,
            normalize_embeddings=True
        )

        semantic_scores = util.cos_sim(
            query_embedding,
            self.chunk_embeddings
        )[0].cpu().numpy()

        # Find the strongest matches across all documents
        best_semantic = float(max(semantic_scores))
        best_tfidf = float(max(tfidf_scores))

        # First check whether the question relates to the available knowledge
        if (
            best_semantic < self.DOMAIN_THRESHOLD
            and best_tfidf < 0.08
        ):
            self.last_search_status = "out_of_domain"
            return []

        # A related question may still lack a suitable answer in the manuals
        if (
            best_semantic < self.SEMANTIC_THRESHOLD
            and best_tfidf < self.TFIDF_THRESHOLD
        ):
            self.last_search_status = "not_found"
            return []

        selected_source = self.detect_source(query)

        results = []

        for index, chunk in enumerate(self.chunks):

            if selected_source and chunk["source"] != selected_source:
                continue

            semantic_score = float(semantic_scores[index])
            tfidf_score = float(tfidf_scores[index])

            # Keep only chunks with a sufficiently strong match
            if (
                semantic_score < self.SEMANTIC_THRESHOLD
                and tfidf_score < self.TFIDF_THRESHOLD
            ):
                continue

            # Hybrid ranking
            ranking_score = (
                0.75 * semantic_score
                + 0.25 * tfidf_score
            )

            ranking_score += self.calculate_keyword_boost(
                query, chunk
            )

            ranking_score += self.calculate_instruction_boost(
                query, chunk
            )

            results.append({
                "source": chunk["source"],
                "chunk_id": chunk["chunk_id"],
                "text": chunk["text"],
                "semantic_score": semantic_score,
                "tfidf_score": tfidf_score,
                "score": ranking_score
            })

        results.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        if not results:
            self.last_search_status = "not_found"
            return []

        self.last_search_status = "ok"

        return results[:top_k]


if __name__ == "__main__":

    search_engine = DocumentSearch()

    while True:

        query = input("\nYou: ")

        if query.lower() in ["exit", "quit", "bye"]:
            break

        results = search_engine.search(query)

        if not results:
            if search_engine.last_search_status == "out_of_domain":
                print(
                    "Sorry, I'm designed to assist with "
                    "real-estate website-related queries."
                )
            else:
                print(
                    "I couldn't find relevant information "
                    "in the available manuals."
                )
            continue

        for result in results:

            print("\nSource:", result["source"])
            print("Chunk ID:", result["chunk_id"])
            print("Semantic Score:", round(result["semantic_score"], 3))
            print("TF-IDF Score:", round(result["tfidf_score"], 3))
            print("Ranking Score:", round(result["score"], 3))
            print("Content:", result["text"])
            print("-" * 50)
