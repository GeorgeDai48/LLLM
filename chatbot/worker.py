
import json
from PySide6.QtCore import QObject, Signal, Slot


class AIWorker(QObject):

    # Signals
    result_ready = Signal(str, list, str, str)
    error_occurred = Signal(str)
    finished = Signal()

    def __init__(
        self,
        user_input,
        history,
        memory_summary,
        chain,
        summarizer_chain,
        web_search=None,
        search_query=None
    ):
        super().__init__()

        self.user_input = user_input
        self.history = history
        self.memory_summary = memory_summary
        self.chain = chain
        self.summarizer_chain = summarizer_chain
        self.web_search = web_search
        self.search_query = search_query

    @Slot()
    def run(self):

        try:
            # --------------------------------
            # Build conversation context
            # --------------------------------

            context = ""

            if self.memory_summary:
                context += (
                    f"Previous conversation summary:\n"
                    f"{self.memory_summary}\n\n"
                )

            for user_msg, ai_msg in self.history:
                context += (
                    f"User: {user_msg}\n"
                    f"AI: {ai_msg}\n"
                )

            # --------------------------------
            # Prepare web search context
            # --------------------------------

            web_context = ""

            if self.search_query:

                if self.web_search is None:
                    raise RuntimeError(
                        "Web search initialization failed."
                    )

                print(
                    f"Performing web search for query: "
                    f"{self.search_query}"
                )

                search_results = self.web_search.search(
                    self.search_query
                )

                if search_results:

                    for i, result in enumerate(
                        search_results,
                        start=1
                    ):
                        web_context += (
                            f"Web Search Result {i}:\n"
                            f"Title: {result['title']}\n"
                            f"URL: {result['url']}\n"
                            f"Content: {result['content']}\n\n"
                        )

                else:
                    web_context = (
                        "No relevant web search results found.\n\n"
                    )

            # --------------------------------
            # Generate AI response
            # --------------------------------

            raw_response = self.chain.invoke({
                "context": context,
                "question": self.user_input,
                "web_context": web_context
            })

            # --------------------------------
            # Parse AI JSON response
            # --------------------------------

            try:
                result = json.loads(raw_response)

                if not isinstance(result, dict):
                    raise ValueError("AI response is not a JSON object.")

                mood = result.get("mood", "neutral")
                response = result.get("response", "")

                # Validate mood
                valid_moods = {
                    "happy",
                    "excited",
                    "sad",
                    "angry",
                    "confused",
                    "curious",
                    "embarrassed",
                    "neutral"
                }

                if mood not in valid_moods:
                    mood = "neutral"

                # Validate response
                if not isinstance(response, str) or not response.strip():
                    response = "I seem to have fried my circuits..."

            except (json.JSONDecodeError, AttributeError, TypeError, ValueError):

                print("Invalid JSON response from AI:")
                print(raw_response)

                mood = "neutral"
                response = (
                    raw_response
                    if raw_response
                    else "I encountered an error generating a response."
                )

            # --------------------------------
            # Update conversation history
            # --------------------------------

            updated_history = self.history + [
                (self.user_input, response)
            ]

            updated_summary = self.memory_summary

            # --------------------------------
            # Condense memory when necessary
            # --------------------------------

            if len(updated_history) >= 50:

                oldest_messages = updated_history[:10]
                old_messages = ""

                for user_msg, ai_msg in oldest_messages:
                    old_messages += (
                        f"User: {user_msg}\n"
                        f"AI: {ai_msg}\n"
                    )

                try:
                    updated_summary = self.summarizer_chain.invoke({
                        "existing_summary": updated_summary,
                        "old_messages": old_messages
                    })

                    updated_history = updated_history[10:]

                    print("Memory condensed")

                except Exception as e:
                    print(f"Memory summarization failed: {e}")

            # --------------------------------
            # Send results to controller
            # --------------------------------

            self.result_ready.emit(
                response,
                updated_history,
                updated_summary,
                mood
            )

        except Exception as e:
            self.error_occurred.emit(str(e))

        finally:
            self.finished.emit()
