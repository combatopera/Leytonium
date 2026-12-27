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

from . import eb
from .common import addparents
from lagoon.text import git
import pytest

@pytest.mark.parametrize('args, expected', [
    ([], ['mine']),
    (['trunk'], ['mine']),
    (['trunk~0'], ['mine', 'old2', 'old1']),
    (['--no-fork-point', 'trunk'], ['mine', 'old2', 'old1']),
])
def test_rewritten_parent(tmp_path, monkeypatch, args, expected):
    monkeypatch.chdir(tmp_path)
    git.init[print]('-b', 'trunk')
    git.config('user.name', 'Ted')
    git.config('user.email', 'ted@example.org')

    def commit(name):
        (tmp_path / name).touch()
        git.add(name)
        git.commit[print]('-m', name)

    commit('base')
    commit('old1')
    commit('old2')
    git.switch[print]('-c', 'topic')
    commit('mine')
    git.switch[print]('-C', 'trunk', 'trunk~2')
    commit('new')
    git.switch[print]('topic')

    addparents('topic', 'trunk')
    monkeypatch.setattr('sys.argv', ['eb', *args])
    monkeypatch.setattr('builtins.input', lambda prompt: '')
    eb.main()

    assert expected == git.log('--format=%s', 'trunk..HEAD').splitlines()
    assert {'base', 'new', *expected} == set(git.ls_files().splitlines())
