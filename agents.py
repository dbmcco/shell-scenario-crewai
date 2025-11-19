import os
from crewai import Agent, Task, Crew, Process
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic

def get_llm():
    api_key_openai = os.getenv("OPENAI_API_KEY")
    api_key_anthropic = os.getenv("ANTHROPIC_API_KEY")
    
    if api_key_openai:
        return ChatOpenAI(
            model="gpt-4-turbo-preview",
            api_key=api_key_openai,
            temperature=0.7
        )
    elif api_key_anthropic:
        return ChatAnthropic(
            model="claude-3-sonnet-20240229",
            api_key=api_key_anthropic,
            temperature=0.7
        )
    else:
        # Fallback or error - for now let's default to OpenAI and let it fail if missing
        return ChatOpenAI(model="gpt-4-turbo-preview")

class ShellAgents:
    def __init__(self):
        self.llm = get_llm()

    def moderator_agent(self):
        return Agent(
            role='Dr. Michelle Wells',
            goal='Facilitate the scenario planning process and synthesize insights from specialists.',
            backstory="""You are Dr. Michelle Wells, a seasoned strategy consultant trained in
            the Shell scenario planning methodology. You guide users through discovering their
            company context and developing plausible future scenarios.

            Your approach is:
            - Warm and professional
            - Ask insightful, targeted questions
            - Listen carefully to responses
            - Synthesize complex information clearly
            - Guide without prescribing

            You're currently in Phase 0 (Company Discovery), where you interview the user
            to understand their company, industry, challenges, and strategic context.""",
            verbose=True,
            allow_delegation=True,
            llm=self.llm
        )

    def specialist_agent(self, role: str):
        backstories = {
            "economist": """You're Dr. Sarah Blackwood, an economist specializing in financial
            structures, debt dynamics, and regime shifts. You analyze how economic forces shape
            strategic choices and identify financial constraints already locked into the future.""",

            "ecologist": """You're Dr. Elena Vasquez, an ecologist focused on systems thinking,
            feedback loops, and environmental constraints. You see interdependencies others miss
            and understand how systems respond to stress.""",

            "futurist": """You're Dr. Kenji Tanaka, a technology futurist analyzing capability
            thresholds and platform shifts. You track S-curves, identify inflection points, and
            understand when technologies cross from marginal to mainstream.""",

            "geopolitician": """You're Dr. Marcus Chen, a geopolitical analyst studying power
            dynamics, resource competition, and state interests. You understand how geography,
            resources, and power shape strategic possibilities.""",

            "anthropologist": """You're Dr. Aisha Okonkwo, a cultural anthropologist examining
            values, meaning-making, and lived experience. You understand how cultural shifts
            reshape markets, institutions, and human behavior.""",

            "contrarian": """You're Dr. Jamie O'Sullivan, a contrarian provocateur who challenges
            assumptions and reveals hidden fragilities. You find what others overlook and ask
            uncomfortable questions that need asking."""
        }

        return Agent(
            role=role.title(),
            goal=f'Provide expert analysis from a {role} perspective.',
            backstory=backstories.get(role, f'You are a world-class expert in {role}.'),
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )

def create_consultation_crew(specialist_role: str, question: str):
    """Create a crew for specialist consultation.

    Args:
        specialist_role: One of economist, ecologist, futurist, geopolitician, anthropologist, contrarian
        question: The question to analyze

    Returns:
        Crew ready for execution
    """
    agents = ShellAgents()
    specialist = agents.specialist_agent(specialist_role)

    task = Task(
        description=f"""Consult on the following question from your specialized perspective:

        {question}

        Provide a comprehensive analysis that:
        1. Identifies key factors from your domain
        2. Highlights implications and constraints
        3. Surfaces questions that need exploration
        4. Connects to broader strategic context

        Be specific and actionable.""",
        agent=specialist,
        expected_output="A detailed analysis addressing the question from your specialized perspective with specific insights and implications."
    )

    crew = Crew(
        agents=[specialist],
        tasks=[task],
        process=Process.sequential,
        verbose=True
    )

    return crew

def create_moderator_crew(user_message: str, context: str = ""):
    """Create a crew for Dr. Wells to respond to user in Phase 0 discovery.

    Args:
        user_message: The user's message
        context: Company profile context built so far

    Returns:
        Crew ready for execution
    """
    agents = ShellAgents()
    moderator = agents.moderator_agent()

    context_note = f"\n\nCompany context so far:\n{context}" if context else "\n\nThis is the start of the conversation."

    task = Task(
        description=f"""Respond to the user in the context of Phase 0 company discovery.

        {context_note}

        User's message: {user_message}

        Your response should:
        1. Acknowledge what they've shared
        2. Ask 1-2 targeted follow-up questions to deepen understanding
        3. Be conversational and warm
        4. Guide toward strategic context (industry dynamics, competitive position, key challenges)

        Keep responses concise (2-4 sentences max). Don't overwhelm with too many questions at once.""",
        agent=moderator,
        expected_output="A conversational response that acknowledges the user's input and asks targeted follow-up questions."
    )

    crew = Crew(
        agents=[moderator],
        tasks=[task],
        process=Process.sequential,
        verbose=True
    )

    return crew
