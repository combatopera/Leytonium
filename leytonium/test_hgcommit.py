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

from .hgcommit import Git
from lagoon.text import git
import pytest

@pytest.fixture
def repo(tmp_path, monkeypatch):
    git.init[print]('-b', 'trunk', tmp_path)
    git.commit[print]('--allow-empty', '-m', 'Craggy Island', env = dict(GIT_AUTHOR_NAME = 'Ted', GIT_AUTHOR_EMAIL = 'ted@craggy.ie', GIT_COMMITTER_NAME = 'Ted', GIT_COMMITTER_EMAIL = 'ted@craggy.ie'), cwd = tmp_path)
    monkeypatch.chdir(tmp_path)
    return tmp_path

def test_main_branch(repo):
    Git.checkbranch()

def test_other_branch(repo):
    git.switch[print]('-c', 'dougal')
    with pytest.raises(SystemExit, match = 'Not a main branch: dougal'):
        Git.checkbranch()

def test_detached(repo):
    git.switch[print]('--detach')
    with pytest.raises(SystemExit, match = 'Not a main branch: HEAD'):
        Git.checkbranch()
