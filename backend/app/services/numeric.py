"""Exact numeric entry parsing; no expression evaluation or float guessing."""
import re
from fractions import Fraction

PATTERN=re.compile(r'-?(?:\d{1,8}/\d{1,8}|(?:\d{1,8}(?:\.\d{1,6})?|\.\d{1,6}))\Z')

def parse_numeric(value):
    if not isinstance(value,str): raise ValueError('Enter an integer, decimal or fraction')
    value=value.strip().replace('−','-')
    if len(value)>20 or not PATTERN.fullmatch(value): raise ValueError('Enter an integer, decimal or fraction')
    try: return Fraction(value)
    except (ValueError,ZeroDivisionError): raise ValueError('Enter a valid fraction with a nonzero denominator') from None
