"""Run python engine.py for an interactive session."""
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
docs = {d['id']: d for d in json.loads((ROOT/'documents.json').read_text(encoding='utf8'))}
STOP = set('a an the and or of in on to for by from with as at is are it'.split())


def tokens(text, boolean=False):
    output = []
    for word in re.findall(r'[a-z0-9]+|[()]', text.lower()):
        if boolean and word in ('and', 'or', '(', ')'):
            output.append(word.upper())
        elif word not in STOP and word not in ('(', ')'):
            output.append(word)
    return output


index = defaultdict(list)
counts = {}
for key in sorted(docs):
    doc = docs[key]
    counts[key] = Counter(tokens(doc['title'] + ' ' + doc['text']))
    for term in counts[key]:
        index[term].append(key)


def boolean_search(query):
    stream = iter(tokens(query, True))
    current = next(stream, None)

    def advance():
        nonlocal current
        current = next(stream, None)

    def atom():
        term = current
        if term is None or term in ('AND', 'OR', ')'):
            raise ValueError('Expected a searchable term or opening parenthesis.')
        advance()
        if term != '(':
            return set(index.get(term, []))
        matches = expression()
        if current != ')':
            raise ValueError('Missing closing parenthesis.')
        advance()
        return matches

    def conjunction():
        matches = atom()
        while current == 'AND':
            advance()
            matches &= atom()
        return matches

    def expression():
        matches = conjunction()
        while current == 'OR':
            advance()
            matches |= conjunction()
        return matches

    result = expression()
    if current is not None:
        raise ValueError('Check parentheses and place AND or OR between terms.')
    return sorted(result)


def vector(frequencies):
    weights = {term: n * math.log(len(docs)/len(index[term]))
               for term, n in frequencies.items() if term in index}
    norm = math.sqrt(sum(w*w for w in weights.values()))
    return {term: w/norm for term, w in weights.items()} if norm else {}


vectors = {key: vector(freq) for key, freq in counts.items()}


def ranked(query):
    q = vector(Counter(tokens(query)))
    scores = []
    for key, v in vectors.items():
        score = sum(w*v.get(term, 0) for term, w in q.items())
        if score > 0:
            scores.append((key, score))
    return sorted(scores, key=lambda pair: (-pair[1], pair[0]))[:5]


def distance(a, b):
    row = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        previous, row = row, [i]
        for j, y in enumerate(b, 1):
            row.append(min(previous[j]+1, row[-1]+1, previous[j-1]+(x != y)))
    return row[-1]


def suggest(query):
    words = tokens(query)
    if len(words) != 1:
        raise ValueError('Enter one non-stop word.')
    return min((distance(words[0], term), term) for term in index)


def search(mode, query):
    if mode == 'spell':
        edits, term = suggest(query)
        return [f'{term} (edit distance {edits})']
    if mode == 'rank':
        return [f"{key}  {score:.4f}  {docs[key]['title']}" for key, score in ranked(query)]
    if mode == 'bool':
        return [f"{key}  {docs[key]['title']}" for key in boolean_search(query)]
    raise ValueError('Choose bool, rank or spell.')


if __name__ == '__main__':
    print('Try bool python AND (SQL OR Java), rank machine learning, spell develper or quit')
    while True:
        try:
            line = input('Search > ').strip()
            if line.lower() == 'quit':
                break
            mode, _, query = line.partition(' ')
            print('\n'.join(search(mode.lower(), query)) or 'No matches.')
        except ValueError as error:
            print(error)
        except (EOFError, KeyboardInterrupt):
            break
