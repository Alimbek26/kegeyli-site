"""Switches of the automatic posts (_src/bdaypost.py): state at the start of the day. Usage: python3 portal/tests/unit/auto_posts_test.py"""
import datetime, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '_src'))
import bdaypost as P
D = datetime.date; r = lambda w, on, at: {'k': 'teacher_bday', 'w': w, 'on': on, 'at': at}
A = lambda rules, day=D(2027, 1, 12), s='misal': P.allowed(s, day, rules)
assert A([]) and A([r('basqa', False, '2027-01-01T00:00:00+00:00')])
assert not A([r('misal', False, '2027-01-11T10:00:00+00:00')]) and not A([r('', False, '2027-01-11T10:00:00+00:00')])
assert A([r('misal', False, '2027-01-11T19:00:01+00:00')]), 'after midnight in Tashkent: today is not touched'
assert not A([r('misal', False, '2027-01-11T18:59:59.123456+00:00')])
assert A([r('misal', False, '2027-01-02T10:00:00+00:00'), r('misal', True, '2027-01-03T10:00:00+00:00')])
assert not A([r('misal', False, '2027-01-02T10:00:00+00:00'), r('misal', True, '2027-02-03T10:00:00+00:00')]), 'switched on later: the old day stays without a post'
assert A([r('', False, '2027-02-02T10:00:00+00:00')]), 'switched off later: the old post stays'
print('ALL PASSED')
