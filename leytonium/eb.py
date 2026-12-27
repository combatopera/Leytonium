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

"""Rebase on the given branch with completion, or parent with confirmation.

With just a branch or the default parent, use its reflog to skip commits
discarded upstream. Use eb --no-fork-point <branch> to replay them too.
"""
from .common import pb
from lagoon.text import git
import sys

def main():
    args = sys.argv[1:]
    if not args:
        args = [b := pb()]
        input(f"Press enter to rebase on: {b}")
    if len(args) == 1 and not args[0].startswith('-'):
        # --fork-point needs a ref, not a commit ID or revision expression.
        ref = git.rev_parse.__verify.__quiet.__symbolic_full_name(args[0], check = False).stdout
        if ref.startswith(('refs/heads/', 'refs/remotes/')):
            args.insert(0, '--fork-point')
    git.rebase[print](*args)

if '__main__' == __name__:
    main()
