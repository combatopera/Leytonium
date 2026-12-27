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

'Rename current branch.'
from .common import thisbranch, args, findproject, infodirname
from lagoon.text import git
from pathlib import Path

def renamebranch(*argv):
    names = [arg for arg in argv if not arg.startswith('-')]
    if len(names) not in (1, 2):
        raise SystemExit('Usage: ren [oldname] newname')
    old = thisbranch() if len(names) == 1 else names[0]
    new = names[-1]
    for name in names:
        git.check_ref_format(f"refs/heads/{name}")
    directory = Path(findproject(), infodirname)
    moves = []
    for suffix in ('', ' slammed'):
        source, target = directory / (old + suffix), directory / (new + suffix)
        if source == target:
            continue
        if target.exists():
            raise SystemExit(f"Branch metadata already exists: {target}")
        if source.is_file():
            moves.append((source, target))
    for _, target in moves:
        target.parent.mkdir(parents = True, exist_ok = True)
    git.branch._m[print](*argv)
    for source, target in moves:
        source.rename(target)

def main():
    renamebranch(*args())

if '__main__' == __name__:
    main()
