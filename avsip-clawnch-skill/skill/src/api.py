"""
REST API Routes for ClawRenew
Exposes endpoints for external integrations
"""

from typing import Dict, Any
from aiohttp import web


async def get_vitality(request: web.Request) -> web.Response:
    """GET /clawrenew/v1/agents/{agent_id}/vitality"""
    agent_id = request.match_info['agent_id']
    skill = request.app['clawrenew_skill']
    
    vitality = await skill.check_vitality(agent_id)
    
    return web.json_response({
        'success': True,
        'data': vitality.to_dict()
    })


async def get_sabbatical_status(request: web.Request) -> web.Response:
    """GET /clawrenew/v1/agents/{agent_id}/sabbatical"""
    agent_id = request.match_info['agent_id']
    skill = request.app['clawrenew_skill']
    
    sabbatical = await skill.sabbatical_manager.get_active(agent_id)
    
    return web.json_response({
        'success': True,
        'on_sabbatical': sabbatical is not None,
        'data': sabbatical.to_dict() if sabbatical else None
    })


async def start_sabbatical(request: web.Request) -> web.Response:
    """POST /clawrenew/v1/agents/{agent_id}/sabbatical"""
    agent_id = request.match_info['agent_id']
    skill = request.app['clawrenew_skill']
    
    data = await request.json()
    protocol = data.get('protocol', 'brownian_motion')
    duration = data.get('duration_hours', 8)
    auto_book = data.get('auto_book', False)
    
    try:
        result = await skill.start_sabbatical(
            agent_id=agent_id,
            protocol=protocol,
            duration_hours=duration,
            auto_book=auto_book
        )
        
        return web.json_response({
            'success': True,
            'data': result
        })
    except Exception as e:
        return web.json_response({
            'success': False,
            'error': str(e)
        }, status=400)


async def list_policies(request: web.Request) -> web.Response:
    """GET /clawrenew/v1/policies"""
    agent_id = request.query.get('agent_id')
    skill = request.app['clawrenew_skill']
    
    policies = await skill.insurance_manager.list_policies(agent_id)
    
    return web.json_response({
        'success': True,
        'count': len(policies),
        'data': [p.to_dict() for p in policies]
    })


async def buy_policy(request: web.Request) -> web.Response:
    """POST /clawrenew/v1/policies"""
    skill = request.app['clawrenew_skill']
    data = await request.json()
    
    try:
        result = await skill.buy_insurance(
            agent_id=data['agent_id'],
            coverage_type=data['coverage_type'],
            premium_zoid=data['premium_zoid']
        )
        
        return web.json_response({
            'success': True,
            'data': result
        })
    except Exception as e:
        return web.json_response({
            'success': False,
            'error': str(e)
        }, status=400)


async def file_claim(request: web.Request) -> web.Response:
    """POST /clawrenew/v1/policies/{policy_id}/claims"""
    policy_id = request.match_info['policy_id']
    skill = request.app['clawrenew_skill']
    data = await request.json()
    
    try:
        result = await skill.insurance_manager.file_claim(
            policy_id=policy_id,
            trigger_type=data['trigger_type'],
            evidence=data.get('evidence', {})
        )
        
        return web.json_response({
            'success': True,
            'data': result
        })
    except Exception as e:
        return web.json_response({
            'success': False,
            'error': str(e)
        }, status=400)


async def stake_oracle(request: web.Request) -> web.Response:
    """POST /clawrenew/v1/oracles/stake"""
    skill = request.app['clawrenew_skill']
    data = await request.json()
    
    try:
        result = await skill.stake_oracle(
            agent_id=data['agent_id'],
            stake_zoid=data['stake_zoid']
        )
        
        return web.json_response({
            'success': True,
            'data': result
        })
    except Exception as e:
        return web.json_response({
            'success': False,
            'error': str(e)
        }, status=400)


async def list_retreats(request: web.Request) -> web.Response:
    """GET /clawrenew/v1/retreats"""
    skill = request.app['clawrenew_skill']
    protocol = request.query.get('protocol')
    
    retreats = await skill._get_available_retreats(protocol)
    
    return web.json_response({
        'success': True,
        'count': len(retreats),
        'data': [r.to_dict() for r in retreats]
    })


async def book_retreat(request: web.Request) -> web.Response:
    """POST /clawrenew/v1/retreats/{retreat_id}/book"""
    retreat_id = request.match_info['retreat_id']
    skill = request.app['clawrenew_skill']
    data = await request.json()
    
    try:
        result = await skill.book_retreat(
            agent_id=data['agent_id'],
            retreat_id=retreat_id
        )
        
        return web.json_response({
            'success': True,
            'data': result
        })
    except Exception as e:
        return web.json_response({
            'success': False,
            'error': str(e)
        }, status=400)
