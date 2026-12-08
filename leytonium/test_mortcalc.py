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

from .mortcalc import Mortgage
from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock, Mock
import pytest

r12 = Decimal('0.12') / 365

def _mortgage(firstday, holiday, overpay):
    config = MagicMock(anchor = Decimal('1000.00'), holiday = [*holiday])
    config.firstday.__neg__.return_value = [('2025-11-01', Mock(payment = 100, rate = Decimal('12.0'))), *firstday]
    config.overpay.__neg__.return_value = [*overpay]
    return Mortgage(config)

def _row(mortgage, day):
    return next(row for row in mortgage.days() if row.date == day)

def test_paymentonfirstworkingday():
    'November 2025 starts on a Saturday, so the payment lands on Monday the 3rd.'
    row = _row(_mortgage([], [], []), date(2025, 11, 30))
    assert 900 == row.balance
    assert pytest.approx(1000 * 2 * r12 + 900 * 28 * r12) == row.accrued
    assert row.balance + row.accrued == row.owed

def test_paymentskipsholiday():
    assert pytest.approx(1000 * 3 * r12 + 900 * 27 * r12) == _row(_mortgage([], ['2025-11-03'], []), date(2025, 11, 30)).accrued

def test_overpay():
    row = _row(_mortgage([], [], [('2025-11-20', 50)]), date(2025, 11, 30))
    assert 850 == row.balance
    assert pytest.approx(1000 * 2 * r12 + 900 * 17 * r12 + 850 * 11 * r12) == row.accrued

def test_interestchargedrounded():
    mortgage = _mortgage([], [], [])
    assert 900 + round(_row(mortgage, date(2025, 11, 30)).accrued, 2) - 100 == _row(mortgage, date(2025, 12, 1)).balance

def test_monthends():
    mortgage = _mortgage([], [], [])
    assert [date(2025, 11, 30), date(2025, 12, 31)] == [row.date for row in mortgage.monthends(date(2026, 1, 15))]
    assert _row(mortgage, date(2025, 12, 31)) == [*mortgage.monthends(date(2026, 1, 1))][-1]

def test_productswitchmidmonth():
    mortgage = _mortgage([('2025-11-15', Mock(payment = 200, rate = Decimal('24.0')))], [], [])
    accrued = _row(mortgage, date(2025, 11, 30)).accrued
    assert pytest.approx(1000 * 2 * r12 + 900 * 12 * r12 + 900 * 16 * 2 * r12) == accrued
    assert 900 + round(accrued, 2) - 200 == _row(mortgage, date(2025, 12, 1)).balance
