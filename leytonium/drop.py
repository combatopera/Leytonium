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

'Drop this branch.'
from .abandon import abandon
from .co import co
from .common import findproject, infodirname, thisbranch
from .dx import dxprogram
from argparse import ArgumentParser
from lagoon.text import git
from pathlib import Path
import sys

def main():
    parser = ArgumentParser()
    parser.add_argument('-f', action = 'store_true')
    args = parser.parse_args()
    root = Path(findproject()).resolve()
    if not args.f and dxprogram(True, None)():
        sys.exit('Unmerged changes!')
    git.rebase.__abort[print](check = False)
    todrop = thisbranch()
    # Git marks branches checked out in other worktrees with a plus.
    branches = [line[2:] for line in git.branch('--no-color').splitlines() if not line.startswith('+')]
    if todrop not in branches or len(branches) < 2:
        sys.exit('No other available branch to switch to.')
    if git.status.__porcelain():
        abandon()
    co(branches[(branches.index(todrop) + 1) % len(branches)])
    git.branch[print]('-D', todrop)
    (root / infodirname / todrop).unlink(missing_ok = True)

if '__main__' == __name__:
    main()
