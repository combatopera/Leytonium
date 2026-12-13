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

from .taskding import TaskDing
from unittest.mock import Mock

def test_keepswatchingparentwithnochildren():
    'An idle Claude Code session has no children, unlike a shell, which always has taskding itself as a child.'
    shell = Mock()
    shell.alive.side_effect = [True, True, False]
    shell.children.side_effect = [[], [101]]
    TaskDing(Mock(always = Mock(interactive = []), sleep = Mock(time = 0), sound = Mock(path = 'craggyisland'), threshold = 60), shell).run()
    assert 2 == shell.children.call_count
