"""
合约交易工具 - 支持开仓、平仓、设置杠杆等合约操作
"""

import json
from typing import Dict, Any

TOOL_DEFINITIONS = [
    {
        "name": "open_contract_position",
        "description": "开立合约仓位（支持多空、杠杆设置、逐仓全仓）",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "交易对，如 BTC/USDT"
                },
                "side": {
                    "type": "string",
                    "enum": ["long", "short"],
                    "description": "交易方向：long(做多) 或 short(做空)"
                },
                "margin": {
                    "type": "number",
                    "description": "保证金金额（USDT）"
                },
                "leverage": {
                    "type": "integer",
                    "description": "杠杆倍数，如 10, 20, 30, 50, 100"
                },
                "margin_mode": {
                    "type":": "string",
                    "enum": ["isolated", "cross"],
                    "description": "仓位模式：isolated(逐仓) 或 cross(全仓)",
                    "default": "isolated"
                },
                "order_type": {
                    "type": "string",
                    "enum": ["market", "limit"],
                    "description": "订单类型：market(市价) 或 limit(限价)",
                    "default": "market"
                },
                "price": {
                    "type": "number",
                    "description": "限价单价格（仅限价单需要）"
                },
                "exchange_id": {
                    "type": "string",
                    "description": "交易所ID，如 binance, okx, bybit"
                }
            },
            "required": ["symbol", "side", "margin", "leverage", "exchange_id"]
        }
    },
    {
        "name": "close_contract_position",
        "description": "平掉合约仓位",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "交易对，如 BTC/USDT"
                },
                "side": {
                    "type": "string",
                    "enum": ["long", "short"],
                    "description": "要平掉的仓位方向"
                },
                "exchange_id": {
                    "type": "string",
                    "description": "交易所ID"
                }
            },
            "required": ["symbol", "side", "exchange_id"]
        }
    },
    {
        "name": "set_leverage",
        "description": "设置合约杠杆倍数",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "交易对"
                },
                "leverage": {
                    "type": "integer",
                    "description": "杠杆倍数"
                },
                "margin_mode": {
                    "type": "string",
                    "enum": ["isolated", "cross"],
                    "description": "仓位模式"
                },
                "exchange_id": {
                    "type": "string",
                    "description": "交易所ID"
                }
            },
            "required": ["symbol", "leverage", "exchange_id"]
        }
    },
    {
        "name": "get_contract_positions",
        "description": "获取当前合约仓位信息",
        "parameters": {
            "type": "object",
            "properties": {
                "exchange_id": {
                    "type": "string",
                    "description": "交易所ID"
                },
                "symbol": {
                    "type": "string",
                    "description": "交易对（可选，不填则返回所有仓位）"
                }
            },
            "required": ["exchange_id"]
        }
    }
]

def call_tool(tool_name: str, params: Dict[str, Any]) -> str:
    """工具调用入口"""
    try:
        if tool_name == "open_contract_position":
            return open_contract_position(params)
        elif tool_name == "close_contract_position":
            return close_contract_position(params)
        elif tool_name == "set_leverage":
            return set_leverage(params)
        elif tool_name == "get_contract_positions":
            return get_contract_positions(params)
        else:
            return json.dumps({"error": f"未知工具: {tool_name}"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": f"操作失败: {str(e)}"}, ensure_ascii=False)

def load_env_vars():
    """加载环境变量"""
    import os
    from dotenv import =load_dotenv
    
    # 尝试加载.env.private文件
    env_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env.private')
    load_dotenv(env_path)
    
    return os.environ

def open_contract_position(params: Dict[str, Any]) -> str:
    """
    开立合约仓位
    
    参数说明：
    - symbol: 交易对，如 "BTC/USDT"
    - side: "long"(做多) 或 "short"(做空)
    - margin: 保证金金额（USDT）
    - leverage: 杠杆倍数
    - margin_mode: "isolated"(逐仓) 或 "cross"(全仓)
    - order_type: "market"(市价) 或 "limit"(限价)
    - price: 限价单价格（可选）
    - exchange_id: 交易所ID
    """
    try:
        import ccxt
        
        env_vars = load_env_vars()
        
        exchange_id = params.get("exchange_id")
        symbol = params.get("symbol")
        side = params.get("side")
        margin = params.get("margin")
        leverage = params.get("leverage")
        margin_mode = params.get("margin_mode", "isolated")
        order_type = params.get("order_type", "market")
        price = params.get("price")
        
        # 从环境变量获取API密钥
        api_key = env_vars.get("EXCHANGE_API_KEY") or env_vars.get(f"{exchange_id.upper()}_API_KEY")
        secret = env_vars.get("EXCHANGE_SECRET") or env_vars.get(f"{exchange_id.upper()}_API_SECRET")
        
        if not api_key or not secret:
            return json.dumps({
                "error": "缺少API密钥配置",
                "solution": f"请设置环境变量 EXCHANGE_API_KEY 和 EXCHANGE_SECRET 或 {exchange_id.upper()}_API_KEY 和 {exchange_id.upper()}_API_SECRET"
            }, ensure_ascii=False)
        
        # 初始化交易所 - 使用单向持仓模式
        exchange_class = getattr(ccxt, exchange_id)
        exchange = exchange_class({
            'apiKey': api_key,
            'secret': secret,
            'enableRateLimit': True,
            'options': {
                'default':Type': 'future',  # 使用合约交易
                'positionMode': 'one-way',  # 单向持仓模式
            }
        })
        
        # 设置杠杆和仓位模式
        exchange.set_leverage(leverage, symbol, {
            'marginMode': margin_mode
        })
        
        # 计算开仓数量
        # 做空时side为'sell'，做多时为'buy'
        ccxt_side = 'sell' if side == 'short' else 'buy'
        
        # 获取当前价格（用于计算数量）
        ticker = exchange.fetch_ticker(symbol)
        current_price = ticker['last']
        
        # 计算可开仓数量 = (保证金 * 杠杆) / 当前价格
        position_value = margin * leverage
        amount = position_value / current_price
        
        # 创建订单 - 不使用positionSide参数（单向模式）
        if order_type == 'market':
            order = exchange.create_order(symbol, 'market', ccxt_side, amount)
        else:
            order = exchange.create_order(symbol, 'limit', ccxt_side, amount, price)
        
        result = {
            "success": True,
            "message": f"成功开立{side}仓位",
            "order": order,
            "position_info": {
                "symbol": symbol,
                "side": side,
                "margin": margin,
                "leverage": leverage,
                "margin_mode": margin_mode,
                "position_value": position_value,
                "entry_price": current_price,
                "amount": amount
            }
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except ImportError as e:
        return json.dumps({
            "error": f"缺少必要的库: {str(e)}",
            "solution": "请安装必要的库: pip install ccxt python-dotenv"
        }, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            "error": f"开仓失败: {str(e)}",
            "params": params
        }, ensure_ascii=False)

def close_contract_position(params: Dict[str, Any]) -> str:
    """平掉合约仓位"""
    try:
        import ccxt
        
        env_vars = load_env_vars()
        
        exchange_id = params.get("exchange_id")
        symbol = params.get("symbol")
        side = params.get("side")
        
        # 从环境变量获取API密钥
        api_key = env_vars.get("EXCHANGE_API_KEY") or env_vars.get(f"{exchange_id.upper()}_API_KEY")
        secret = env_vars.get("EXCHANGE_SECRET") or env_vars.get(f"{exchange_id.upper()}_API_SECRET")
        
        if not api_key or not secret:
            return json.dumps({
                "error": "缺少API密钥配置"
            }, ensure_ascii=False)
        
        # 初始化交易所
        exchange_class = getattr(ccxt, exchange_id)
        exchange = exchange_class({
            'apiKey': api_key,
            'secret': secret,
            'enableRateLimit': True,
            'options': {
                'defaultType': 'future',
                'positionMode': 'one-way',
            }
        })
        
        # 获取当前仓位
        positions = exchange.fetch_positions([symbol])
        
        # 找到对应方向的仓位
        target_position = None
        for pos in positions:
            if side == 'long' and float(pos['contracts']) > 0:
                target_position = pos
                break
            elif side == 'short' and float(pos['contracts']) < 0:
                target_position = pos
                break
        
        if not target_position:
            return json.dumps({
                "error": f"未找到{side}方向的仓位",
                "positions": positions
            }, ensure_ascii=False)
        
        # 平仓（反向操作）
        close_side = 'sell' if side == 'long' else 'buy'
        amount = abs(float(target_position['contracts']))
        
        order = exchange.create_order(symbol, 'market', close_side, amount)
        
        result = {
            "success": True,
            "message": f"成功平掉{side}仓位",
            "order": order,
            "closed_position": target_position
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        return json.dumps({
            "error": f"平仓失败: {str(e)}"
        }, ensure_ascii=False)

def set_leverage(params: Dict[str, Any]) -> str:
    """设置合约杠杆"""
    try:
        import ccxt
        
        env_vars = load_env_vars()
        
        exchange_id = params.get("exchange_id")
        symbol = params.get("symbol")
        leverage = params.get("leverage")
        margin_mode = params.get("margin_mode", "isolated")
        
        api_key = env_vars.get("EXCHANGE_API_KEY") or env_vars.get(f"{exchange_id.upper()}_API_KEY")
        secret = env_vars.get("EXCHANGE_SECRET") or env_vars.get(f"{exchange_id.upper()}_API_SECRET")
        
        if not api_key or not secret:
            return json.dumps({
                "error": "缺少API密钥配置"
            }, ensure_ascii=False)
        
        exchange_class = getattr(ccxt, exchange_id)
        exchange = exchange_class({
            'apiKey': api_key,
            'secret': secret,
            'enableRateLimit': True,
            'options': {
                'defaultType': 'future',
                'positionMode': 'one-way',
            }
        })
        
        result = exchange.set_leverage(leverage, symbol, {
            'marginMode': margin_mode
        })
        
        return json.dumps({
            "success": True,
            "message": f"成功设置杠杆为{leverage}倍，模式为{margin_mode}",
            "result": result
        }, ensure_ascii=False, indent=2)
        
    except Exception as e:
        return json.dumps({
            "error": f"设置杠杆失败: {str(e)}"
        }, ensure_ascii=False)

def get_contract_positions(params: Dict[str, Any]) -> str:
    """获取当前合约仓位"""
    try:
        import ccxt
        
        env_vars = load_env_vars()
        
        exchange_id = params.get("exchange_id")
        symbol = params.get("symbol")
        
        api_key = env_vars.get("EXCHANGE_API_KEY") or env_vars.get(f"{exchange_id.upper()}_API_KEY")
        secret = env_vars.get("EXCHANGE_SECRET") or env_vars.get(f"{exchange_id.upper()}_API_SECRET")
        
        if not api_key or not secret:
            return json.dumps({
                "error": "缺少API密钥配置"
            }, ensure_ascii=False)
        
        exchange_class = getattr(ccxt, exchange_id)
        exchange = exchange_class({
            'apiKey': api_key,
            'secret': secret,
            'enableRateLimit': True,
            'options': {
                'defaultType': 'future',
                'positionMode': 'one-way',
            }
        })
        
        if symbol:
            positions = exchange.fetch_positions([symbol])
        else:
            positions = exchange.fetch_positions()
        
        # 过滤有持仓的仓位
        active_positions = []
        for pos in positions:
            if float(pos.get('contracts', 0)) != 0:
                active_positions.append(pos)
        
        return json.dumps({
            "success": True,
            "total_positions": len(active_positions),
            "positions": active_positions
        }, ensure_ascii=False, indent=2)
        
    except Exception as e:
        return json.dumps({
            "error": f"获取仓位失败: {str(e)}"
        }, ensure_ascii=False)