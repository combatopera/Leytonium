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

from . import common
from lagoon.text import git
import pytest

@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    git.init[print]('-b', 'trunk')
    git.config('user.name', 'Ted')
    git.config('user.email', 'ted@example.org')
    git.commit[print]('--allow-empty', '-m', 'base')
    return tmp_path

def test_rename_with_saved_commits(repo, monkeypatch):
    from . import ren
    git.switch[print]('-c', 'topic')
    common.addparents('topic', 'trunk')
    saved = git.rev_parse('HEAD').splitlines()
    common.savecommits(saved)
    monkeypatch.setattr('sys.argv', ['ren', 'new/topic'])
    ren.main()
    assert 'trunk' == common.pb()
    assert saved == common.savedcommits()
    assert not (repo / '.pb' / 'topic slammed').exists()

def test_rename_without_metadata(repo, monkeypatch):
    from . import ren
    monkeypatch.setattr('sys.argv', ['ren', 'main'])
    ren.main()
    assert 'main' == common.thisbranch()

def test_rename_preserves_existing_saved_commits(repo, monkeypatch):
    from . import ren
    common.savecommits(['old'])
    (repo / '.pb' / 'new slammed').write_text('previous\n')
    monkeypatch.setattr('sys.argv', ['ren', 'new'])
    with pytest.raises(SystemExit, match = 'new slammed'):
        ren.main()
    assert 'trunk' == common.thisbranch()
    assert ['old'] == common.savedcommits()
    assert 'previous\n' == (repo / '.pb' / 'new slammed').read_text()

def test_drop_in_linked_worktree(repo, monkeypatch):
    from . import drop
    git.branch('z-spare')
    (repo / '.git/info/exclude').write_text('.pb/\n')
    linked = repo / 'linked'
    git.worktree.add[print]('-b', 'topic', linked)
    monkeypatch.chdir(linked)
    common.addparents('topic', 'trunk')
    (linked / 'subdir').mkdir()
    monkeypatch.chdir(linked / 'subdir')
    monkeypatch.setattr('sys.argv', ['drop', '-f'])
    drop.main()
    assert 'z-spare' == common.thisbranch()
    assert 'topic' not in common.AllBranches().names
    assert not (linked / '.pb/topic').exists()

def test_drop_without_available_branch(repo, monkeypatch):
    from . import drop
    git.worktree.add[print]('-b', 'topic', repo / 'linked')
    monkeypatch.chdir(repo / 'linked')
    monkeypatch.setattr('sys.argv', ['drop', '-f'])
    with pytest.raises(SystemExit, match = 'No other available branch'):
        drop.main()
    assert 'topic' == common.thisbranch()

@pytest.mark.parametrize('local, expected', [(True, 'stable'), (False, 'origin/stable')])
def test_prepare_origin_head(repo, monkeypatch, local, expected):
    from . import prepare
    git.update_ref('refs/remotes/origin/stable', 'HEAD')
    git.symbolic_ref('refs/remotes/origin/HEAD', 'refs/remotes/origin/stable')
    if local:
        git.branch('stable')
    git.switch[print]('-c', 'topic')
    common.addparents('topic', 'trunk')
    monkeypatch.setattr('sys.argv', ['prepare'])
    prepare.main()
    assert expected == common.pb()
    assert 'trunk' == common.pb('topic.bak')

@pytest.mark.parametrize('args, expected', [([], 'trunk'), (['--base', 'release'], 'release')])
def test_prepare_replays_in_order(repo, monkeypatch, args, expected):
    from . import prepare
    git.branch('release')
    git.branch('parent')
    git.switch[print]('-c', 'topic')
    common.addparents('topic', 'parent')
    for text in ['first', 'second']:
        (repo / 'file').write_text(text)
        git.add('file')
        git.commit[print]('-m', text)
    monkeypatch.setattr('sys.argv', ['prepare', *args])
    prepare.main()
    assert expected == common.pb()
    assert 'second' == (repo / 'file').read_text()
    assert ['second', 'first'] == git.log('--format=%s', f"{expected}..HEAD").splitlines()

@pytest.mark.parametrize('base', ['missing', 'release'])
def test_prepare_preflight_keeps_branch(repo, monkeypatch, base):
    from . import prepare
    git.branch('release')
    git.switch[print]('-c', 'topic')
    common.addparents('topic', 'trunk')
    if base == 'release':
        (repo / 'pending').touch()
        git.add('pending')
    monkeypatch.setattr('sys.argv', ['prepare', '--base', base])
    with pytest.raises(SystemExit):
        prepare.main()
    assert 'topic' == common.thisbranch()
    assert 'trunk' == common.pb()
    assert 'topic.bak' not in common.AllBranches().names

def test_st_before_first_commit(tmp_path, monkeypatch, capfd):
    from . import st
    from unittest.mock import MagicMock
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(st, 'clear', MagicMock())
    git.init[print]('-b', 'trunk')
    (tmp_path / 'first.txt').touch()
    st.main()
    assert 'first.txt' in capfd.readouterr().out
