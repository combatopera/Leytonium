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

'Recreate the current branch on the default branch or --base, keeping a .bak branch.'
from .common import thisbranch, pb, AllBranches, addparents
from .ren import renamebranch
from argparse import ArgumentParser
from lagoon.text import git

def _defaultbase(names):
    ref = git.symbolic_ref.__quiet('refs/remotes/origin/HEAD', check = False).stdout.strip()
    if ref.startswith('refs/remotes/origin/'):
        local = ref[len('refs/remotes/origin/'):]
        return local if local in names else f"origin/{local}"
    return next((b for b in ('master', 'main', 'trunk') if b in names), None)

def main():
    parser = ArgumentParser()
    parser.add_argument('--base', help = 'branch to build on instead of the default')
    base = parser.parse_args().base
    allbranches = AllBranches()
    if base is None:
        base = _defaultbase(allbranches.names)
    if not base:
        parser.error('Cannot determine default branch. Specify --base.')
    if base not in allbranches.names and git.show_ref.__verify.__quiet(f"refs/remotes/{base}", check = False).returncode:
        parser.error(f"Unknown base branch: {base}")
    name = thisbranch()
    if name == base or pb() == base:
        parser.error(f"Already on or based on {base}!")
    if git.status.__porcelain('--untracked-files=no'):
        parser.error('Commit or stash tracked changes before preparing this branch.')
    commits = [commit for commit, _ in allbranches.branchcommits(name)]
    renamebranch(f"{name}.bak")
    git.checkout._b[print](name, base)
    addparents(name, base)
    if commits:
        git.cherry_pick[print](*reversed(commits))

if '__main__' == __name__:
    main()
