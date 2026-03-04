
from langdetect import detect
import re
from difflib import get_close_matches

print('Starting test')
text = '???? kal ?? ??? 5 ticket chahiye'

print('Testing detect')
print(detect(text))

print('Testing tokens')
print(re.findall(r"[\w']+", text.lower()))

def fuzzy(w, lst):
    return bool(get_close_matches(w, lst, n=1, cutoff=0.80))

print('Testing fuzzy')
words = re.findall(r"[\w']+", text.lower())
for w in words:
    print(w, fuzzy(w, ['ticket', 'hi', 'book']))

print('Done')

