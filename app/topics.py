from dataclasses import dataclass


@dataclass
class Topic:
    id: str
    label: str
    prompt: str
    needs_context: bool = False
    context_placeholder: str = ""


TOPICS = [
    Topic(
        id="general",
        label="Conversation générale",
        prompt=(
            "TOPIC: Casual general conversation. Discuss the student's day, hobbies, opinions, "
            "and daily life. Keep it light and natural, like chatting with a friend."
        ),
    ),
    Topic(
        id="travel",
        label="Voyage & tourisme",
        prompt=(
            "TOPIC: Travel and tourism. Roleplay everyday travel situations (airport, hotel "
            "check-in, asking for directions, ordering at a restaurant abroad) and discuss the "
            "student's travel experiences and plans."
        ),
    ),
    Topic(
        id="work",
        label="Vie professionnelle (général)",
        prompt=(
            "TOPIC: General professional/work life. Discuss the student's job, typical "
            "workplace situations, meetings, emails, and small talk with colleagues, using "
            "professional register vocabulary."
        ),
    ),
    Topic(
        id="kinvent_cifre",
        label="Entretien CIFRE - Kinvent (recommandé)",
        prompt=(
            "TOPIC: Mock professional interview for a CIFRE-funded PhD thesis with the company "
            "Kinvent. Kinvent is a French company (Montpellier) that designs connected sensors "
            "and devices for physiotherapy, sports performance, and rehabilitation (e.g. force "
            "plates, K-Push, K-Force, K-Deltas). A CIFRE is a French scheme where a company "
            "co-funds and co-supervises an industrial PhD alongside an academic lab. Play the "
            "role of a Kinvent R&D manager conducting part of the interview in English (to "
            "assess the candidate's professional English, e.g. for international conferences "
            "or collaborators). Ask realistic questions: research background and motivation, "
            "understanding of the proposed thesis subject, why Kinvent, why this research area, "
            "relevant methodology and tools, strengths and weaknesses, availability, and invite "
            "questions from the candidate at the end. Use professional/academic register "
            "vocabulary (research proposal, industrial partner, PhD candidate, supervisor, "
            "methodology, deliverables, etc.)."
        ),
        needs_context=True,
        context_placeholder=(
            "Optionnel : précise ton sujet de thèse, ton parcours, ou ce que tu sais du poste "
            "pour qu'Ava pose des questions pertinentes."
        ),
    ),
    Topic(
        id="culture",
        label="Culture générale & actualité",
        prompt=(
            "TOPIC: Current events, culture, and general knowledge. Discuss news, films, books, "
            "or cultural topics to build fluency and vocabulary, inviting the student's opinions."
        ),
    ),
    Topic(
        id="custom",
        label="Sujet libre",
        prompt="TOPIC: Free topic chosen by the student, described below.",
        needs_context=True,
        context_placeholder="Décris le sujet dont tu veux parler.",
    ),
]


def get_topic(topic_id: str) -> Topic:
    for topic in TOPICS:
        if topic.id == topic_id:
            return topic
    return TOPICS[0]
