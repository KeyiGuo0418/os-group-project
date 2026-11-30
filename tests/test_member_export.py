# -*- coding: utf-8 -*-
"""成员四模块单元测试：覆盖 TC-05～TC-11 与 BUG-02/03/04 回归。"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, init_demo_data  # noqa: E402
from models import Club, ClubMember, OperationLog, User, db  # noqa: E402


@pytest.fixture()
def client():
    app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite://'})
    with app.app_context():
        db.create_all()
        db.session.add_all([
            User(username='admin', password='123456', role='admin', real_name='管理员'),
            User(username='leader01', password='123456', role='leader', real_name='李社长'),
            User(username='student01', password='123456', role='student', real_name='王同学'),
            User(username='user02', password='123456', role='student', real_name='赵同学'),
        ])
        db.session.commit()
        db.session.add_all([
            Club(name='摄影协会', category='文艺', intro='摄影交流', member_count=3),
            Club(name='算法兴趣组', category='学术科技', intro='算法讨论', member_count=8),
            Club(name='篮球社', category='体育', intro='周末约球', member_count=25),
        ])
        db.session.commit()
        db.session.add_all([
            ClubMember(club_id=1, user_id=2, role_in_club='leader'),
            ClubMember(club_id=1, user_id=3, role_in_club='student'),
            ClubMember(club_id=1, user_id=4, role_in_club='student'),
        ])
        db.session.commit()
    with app.test_client() as c:
        yield c


def login(client, username):
    return client.post('/api/login', json={'username': username, 'password': '123456'})


def test_list_members_requires_login(client):
    """TC-01 类场景：未登录访问受限接口返回 401。"""
    resp = client.get('/api/clubs/1/members')
    assert resp.status_code == 401
    assert resp.get_json()['code'] == 401


def test_cross_club_access_denied(client):
    """TC-07：社长仅有社团 1 管理权，访问社团 3 成员名单返回 403。"""
    login(client, 'leader01')
    resp = client.get('/api/clubs/3/members')
    assert resp.status_code == 403
    assert resp.get_json()['code'] == 403


def test_list_members_ok(client):
    """TC-05：社长查看本社团成员名单。"""
    login(client, 'leader01')
    body = client.get('/api/clubs/1/members').get_json()
    assert body['code'] == 200
    assert body['data']['total'] == 3


def test_change_role(client):
    login(client, 'leader01')
    resp = client.put('/api/clubs/1/members/3/role', json={'roleInClub': 'student'})
    assert resp.status_code == 200
    resp = client.put('/api/clubs/1/members/3/role', json={'roleInClub': 'leader'})
    assert resp.get_json()['data']['roleInClub'] == 'leader'


def test_remove_member_syncs_count(client):
    """TC-06 + BUG-02 回归：移除后人数减 1，并写日志。"""
    login(client, 'leader01')
    resp = client.delete('/api/clubs/1/members/4?reason=长期未参与活动')
    assert resp.status_code == 200
    assert resp.get_json()['data']['memberCount'] == 2
    with client.application.app_context():
        assert ClubMember.query.filter_by(club_id=1, user_id=4).first() is None
        assert OperationLog.query.filter_by(action='remove_member').count() == 1


def test_remove_member_requires_reason(client):
    login(client, 'leader01')
    resp = client.delete('/api/clubs/1/members/4')
    assert resp.status_code == 400


def test_update_intro_records_changed_fields(client):
    """TC-08 + BUG-01 回归：保存简介成功并记录变更字段。"""
    login(client, 'leader01')
    body = client.put('/api/clubs/1', json={'intro': '校园摄影交流与后期分享'}).get_json()
    assert body['code'] == 200
    assert '简介' in body['data']['changedFields']
    with client.application.app_context():
        log = OperationLog.query.filter_by(action='update_club').first()
        assert '摄影交流 -> 校园摄影交流与后期分享' in log.detail


def test_leader_cannot_change_name(client):
    """TC-09：社长提交名称修改被拒绝。"""
    login(client, 'leader01')
    resp = client.put('/api/clubs/1', json={'name': '新名字'})
    assert resp.status_code == 403


def test_admin_can_change_name(client):
    login(client, 'admin')
    resp = client.put('/api/clubs/1', json={'name': '校园摄影协会'})
    assert resp.status_code == 200


def test_filter_and_clear(client):
    """TC-10 + BUG-03 回归：组合筛选生效，清空条件后恢复全量。"""
    login(client, 'student01')
    body = client.get('/api/clubs?category=文艺&min_members=2').get_json()
    assert body['data']['total'] == 1
    body = client.get('/api/clubs?category=&min_members=').get_json()
    assert body['data']['total'] == 3


def test_export_csv_with_bom(client):
    """TC-11 + BUG-04 回归：导出 CSV 带 UTF-8 BOM，字段与页面一致。"""
    login(client, 'student01')
    resp = client.get('/api/clubs/export?category=文艺')
    assert resp.status_code == 200
    assert resp.data.startswith(b'\xef\xbb\xbf')
    text = resp.data.decode('utf-8-sig')
    assert '社团名称' in text and '摄影协会' in text
    assert '导出时间' in text
