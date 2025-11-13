def calculate_score(text: str):
    keywords = ['python','react','node','aws','sql','java','docker']
    text_lower = (text or '').lower()
    found = sum(1 for k in keywords if k in text_lower)
    word_count = len((text or '').split())
    score = min(100, 30 + int((found / len(keywords)) * 50) + int(min(word_count / 2000 * 20, 20)))
    suggestions = []
    if found < 3:
        suggestions.append('Add more role-relevant keywords (e.g., Python, AWS, SQL).')
    if word_count < 200:
        suggestions.append('Expand experience bullets to reach ~200+ words.')
    return {'score': score, 'suggestions': suggestions}
