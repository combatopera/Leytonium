# Copyright 2020 Andrzej Cichocki

# This file is part of Leytonium.
#
# Leytonium is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Leytonium is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Leytonium.  If not, see <http://www.gnu.org/licenses/>.

'Instant mortgage statement.'
from argparse import ArgumentParser
from aridity.config import ConfigCtrl
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from functools import cache

maxmonth = timedelta(31)
oneday = timedelta(1)

def _days(start, end):
    return int((end - start) / oneday)

@cache
def _yearlen(year):
    return _days(date(year, 1, 1), date(year + 1, 1, 1))

@dataclass
class Period:

    firstday: object
    payment: object
    rate: object

@dataclass
class Day:

    date: object
    accrued: object
    balance: object

    @property
    def owed(self):
        return self.balance + self.accrued

class Mortgage:

    def __init__(self, config):
        self.anchor = config.anchor
        self.periods = [Period(date.fromisoformat(k), c.payment, c.rate / 100) for k, c in -config.firstday]
        for p, q in zip(self.periods, self.periods[1:]):
            assert p.firstday < q.firstday
        self.holidays = set(map(date.fromisoformat, config.holiday))
        self.overpays = {date.fromisoformat(k): v for k, v in -config.overpay}

    def _period(self, day):
        return [p for p in self.periods if p.firstday <= day][-1]

    def days(self):
        'Yield each Day until paid off, where accrued is the interest so far this month and balance excludes it.'
        balance = self.anchor
        mark = self.periods[0].firstday
        while True:
            nextmark = (mark + maxmonth).replace(day = 1)
            paymark = mark
            while paymark.weekday() > 4 or paymark in self.holidays:
                paymark += oneday
            payments = defaultdict(int)
            payments[paymark] = self._period(paymark).payment
            for m, p in self.overpays.items():
                if m.year == mark.year and m.month == mark.month:
                    payments[m] += p
            payments[nextmark] = 0
            interest = 0
            cursor = mark
            for m, p in sorted(payments.items()):
                for d in range(_days(cursor, m)):
                    if balance <= 0:
                        return
                    day = cursor + timedelta(d)
                    dayrate = self._period(day).rate / _yearlen(day.year)
                    interest += balance * dayrate
                    yield Day(day, interest, balance)
                cursor = m
                balance -= p
            balance += round(interest, 2)
            mark = nextmark

    def monthends(self, before):
        'Yield the last Day of each month ending before the given date.'
        for day in self.days():
            if day.date >= before:
                break
            if 1 == (day.date + oneday).day:
                yield day

def main():
    config = ConfigCtrl().loadappconfig(main, 'mortcalc.arid')
    parser = ArgumentParser()
    parser.add_argument('--short', action = 'store_true')
    parser.parse_args(namespace = config.cli)
    mortgage = Mortgage(config)
    if config.short:
        for day in [*mortgage.monthends(date.today().replace(day = 1))][-2:]:
            print(day.date, day.owed)
    else:
        value = config.value
        for day in mortgage.days():
            print(day.date, day.accrued, day.owed, day.owed / value * 100, day.balance)

if '__main__' == __name__:
    main()
