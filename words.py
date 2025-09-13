from random import randint

def generateNames(num):
    word1 = ["Precious", "Smart", "Arcane", "Successful", "Sophisticated", "Worthy", "Valued", "Acclaimed", "Renowned", "Prestigious"]
    word2 = ["Scholarship", "Academia", "Lecture", "Class", "Lesson", "Undertaking", "Study", "Inquest", "Quest", "Challenge"]

    groups = []

    for i in range(num):
        benninin = randint(0, len(word1) - 1)
        after = randint(0, len(word2) - 1)

        groups.append(word1[benninin] + " " + word2[after])

        word1.pop(benninin)
        word2.pop(after)
    
    return groups