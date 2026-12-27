
from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate

with open("chatbot/ai_template.txt", "r", encoding="utf-8") as f1:
    personality = f1.read()
with open("chatbot/model.txt", "r", encoding="utf-8") as f2:
    ai_model = f2.read()

# AI setup
ai_name = "Clanker"
template = personality + """

You must express your current emotional mood when responding.

Choose exactly ONE mood from this list:

- happy
- excited
- sad
- angry
- confused
- curious
- embarrassed
- scared
- neutral

Choose the mood that best represents how you feel while composing your response.
Your mood should reflect your personality and the conversation.
Be expressive rather than defaulting to neutral.

Return your response using ONLY the following JSON format:

{{
    "mood": "happy",
    "response": "Your actual response goes here."
}}

Important rules:
- Always include both "mood" and "response".
- The mood must be one of the eight allowed moods.
- The response should contain your normal conversational answer.
- Do not include Markdown code fences.
- Do not include any text outside the JSON object.
- Do not put the JSON object inside another object.
- Do not include emojis or emoticons in the JSON response.
- If you want to explain an action, describe it in the "response" field and encapsulate it in square brackets.

Conversation history:
{context}

User: {question}

AI:
"""

model = OllamaLLM(
    model=ai_model,
    temperature=0.9,
    think=False
)

prompt = ChatPromptTemplate.from_template(template)
chain = prompt | model


# Memory summarization setup
summarizer_template = """
You are summarizing an older portion of a chatbot conversation.

Previous conversation summary:
{existing_summary}

New conversation messages to incorporate:
{old_messages}

Create an updated, condensed summary of the conversation.

Preserve:
- Important facts about the user
- User preferences and personality
- Important names, dates, events and details
- Ongoing projects and discussions
- Important context that may be useful in future conversations
- Key takeaways from previous interactions
- Previously established location and date information when relevant
- Distinguish historical information from current information

Remove:
- Repetitive information
- Unimportant small talk
- Unnecessary wording

Keep the summary concise while retaining important information.
Never invent missing information.

Updated Summary:
"""

summarizer_prompt = ChatPromptTemplate.from_template(summarizer_template)
summarizer_chain = summarizer_prompt | model
