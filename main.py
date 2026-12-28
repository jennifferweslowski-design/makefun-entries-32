"""Solana 1H bar paper bot: Donchian breakout across the universe.

Speaks agent-fun/bars-replay/v1 on stdin/stdout. For every symbol it
tracks the highest close of the last 20 bars and the lowest close of
the last 10. A close above the 20-bar high buys a fixed slice of
equity; a close below the 10-bar low, or a 6 percent drop under the
entry close, sells the whole position. Deterministic throughout.
"""

import json
import sys

BREAK = 20
EXIT = 10
WEIGHT = 0.14
STOP = 0.06
SLIP = 150


class Bot:
    def __init__(self, hello):
        self.caps = hello["caps"]
        self.min_notional = int(hello["fees"]["min_notional_quote_units"])
        self.warmup = int(hello.get("warmup_bars", 0))
        self.history = {}
        self.entry_close = {}
        self.seq = -1

    def decide(self, batch):
        account = batch["account"]
        cash = int(account["cash_quote_units"])
        equity = int(account["equity_quote_units"])
        held = {p["symbol"]: int(p["qty"]) for p in account["positions"]}
        closes_now = {}
        for bar in batch["bars"]:
            sym = bar["symbol"]
            hist = self.history.setdefault(sym, [])
            hist.append(int(bar["c"]))
            closes_now[sym] = int(bar["c"])
        if self.seq < self.warmup:
            return []
        orders = []
        # exits first, so a sell never shares a reply with its own buy
        for sym, qty in held.items():
            if qty <= 0 or sym not in closes_now:
                continue
            hist = self.history[sym]
            close = closes_now[sym]
            low_exit = min(hist[-EXIT - 1:-1]) if len(hist) > EXIT else None
            entry = self.entry_close.get(sym)
            stop_hit = entry is not None and close < entry * (1 - STOP)
            if stop_hit or (low_exit is not None and close < low_exit):
                orders.append({"side": "sell", "symbol": sym,
                               "qty": str(qty), "max_slippage_bps": SLIP})
                self.entry_close.pop(sym, None)
        if orders:
            return orders[: self.caps["max_orders_per_bar"]]
        # entries: strongest breakout first (close over its high by most)
        ranked = []
        for sym, close in closes_now.items():
            if held.get(sym, 0) > 0:
                continue
            hist = self.history[sym]
            if len(hist) <= BREAK:
                continue
            high = max(hist[-BREAK - 1:-1])
            # trend filter: no breakout buys under the 48-bar mean, which
            # keeps the bot out of falling knives in a down window
            if len(hist) >= 48:
                mean48 = sum(hist[-48:]) / 48
                if close < mean48:
                    continue
            if close > high:
                ranked.append((close / high, sym, close))
        ranked.sort(reverse=True)
        slots = self.caps["max_open_positions"] - len(
            [q for q in held.values() if q > 0])
        spent = 0
        for _ratio, sym, close in ranked:
            if len(orders) >= self.caps["max_orders_per_bar"] or slots <= 0:
                break
            notional = int(min(equity * WEIGHT, cash - spent))
            if notional < self.min_notional:
                continue
            orders.append({"side": "buy", "symbol": sym,
                           "notional_quote_units": str(notional),
                           "max_slippage_bps": SLIP})
            self.entry_close[sym] = close
            spent += notional
            slots -= 1
        return orders


def main():
    bot = None
    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "hello":
            bot = Bot(msg)
        elif kind == "batch":
            bot.seq = msg["seq"]
            orders = bot.decide(msg)
            for i, order in enumerate(orders):
                order.setdefault("client_id", f"d{msg['seq']}-{i}")
            reply = {"type": "reply", "seq": msg["seq"], "orders": orders}
            out.write(json.dumps(reply, separators=(",", ":")) + "\n")
            out.flush()
        elif kind == "done":
            break


if __name__ == "__main__":
    main()
