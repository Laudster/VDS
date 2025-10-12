from random import randint

def generateNames(num):
    word1 = [
        "Precious", "Smart", "Arcane", "Successful", "Sophisticated", "Worthy", "Valued", "Acclaimed", "Renowned", "Prestigious",
        # Added words for word1 (approx. 30 more)
        "Esteemed", "Distinguished", "Illustrious", "Eminent", "Venerated", "Revered", "Honored", "Respected",
        "Brilliant", "Intelligent", "Perceptive", "Astute", "Sagacious", "Discerning", "Clever", "Insightful",
        "Refined", "Cultivated", "Elegant", "Gracious", "Polished", "Urbane", "Chic", "Tasteful",
        "Triumphant", "Flourishing", "Prosperous", "Effective", "Accomplished", "Masterful"
    ]

    word2 = [
        "Scholarship", "Academia", "Lecture", "Class", "Lesson", "Undertaking", "Study", "Inquest", "Quest", "Challenge",
        # Added words for word2 (approx. 30 more)
        "Education", "Learning", "Instruction", "Tuition", "Pedagogy", "Didactics", "Enlightenment", "Knowledge",
        "Research", "Inquiry", "Exploration", "Investigation", "Examination", "Analysis", "Experiment", "Probe",
        "Endeavor", "Venture", "Project", "Initiative", "Mission", "Campaign", "Exploit", "Feat",
        "Discourse", "Seminar", "Workshop", "Tutorial", "Curriculum", "Discipline"
    ]
    groups = []

    for i in range(num):
        benninin = randint(0, len(word1) - 1)
        after = randint(0, len(word2) - 1)

        groups.append(word1[benninin] + " " + word2[after])

        word1.pop(benninin)
        word2.pop(after)
    
    return groups