// TraderBotSync EA - free MT5 demo sync (runs once per GitHub Actions cycle)
// Reads open signals JSON from the traderbot repo, mirrors them on this account.
#property strict
input string SignalsURL = "https://raw.githubusercontent.com/po3eci-trader/traderbot/main/signals.json";
input double RiskUSD = 15.0;
input long   Magic = 20261223;
input int    TestPositions = 0; // 1 = open small demo test positions once

string JsonStr(string s, string key) {
   int p = StringFind(s, "\"" + key + "\"");
   if(p < 0) return "";
   int c = StringFind(s, ":", p); int q1 = StringFind(s, "\"", c + 1);
   int q2 = StringFind(s, "\"", q1 + 1);
   if(q1 < 0 || q2 < 0) return "";
   return StringSubstr(s, q1 + 1, q2 - q1 - 1);
}
double JsonNum(string s, string key) {
   int p = StringFind(s, "\"" + key + "\"");
   if(p < 0) return 0;
   int c = StringFind(s, ":", p) + 1;
   return StringToDouble(StringSubstr(s, c, 32));
}

void OpenTest(string sym, string tag) {
   if(!SymbolSelect(sym, true)) { Print("test symbol unavailable ", sym); return; }
   for(int j = PositionsTotal() - 1; j >= 0; j--) {
      PositionGetTicket(j);
      if(PositionGetInteger(POSITION_MAGIC) == Magic && PositionGetString(POSITION_COMMENT) == tag) return;
   }
   double ask = SymbolInfoDouble(sym, SYMBOL_ASK);
   if(ask <= 0) return;
   MqlTradeRequest req; MqlTradeResult tres; ZeroMemory(req); ZeroMemory(tres);
   req.action = TRADE_ACTION_DEAL; req.symbol = sym;
   req.volume = SymbolInfoDouble(sym, SYMBOL_VOLUME_MIN);
   req.type = ORDER_TYPE_BUY; req.price = ask;
   req.tp = ask * 1.005; req.sl = ask * 0.995;
   req.magic = Magic; req.comment = tag; req.deviation = 50;
   req.type_filling = ORDER_FILLING_IOC;
   if(!OrderSend(req, tres)) Print("test order failed ", sym, " ", GetLastError(), " ", tres.retcode);
   else Print("test opened ", sym, " ", tag);
}
int OnInit() {
   if(TestPositions == 1) { OpenTest("EURUSD", "test_eurusd"); OpenTest("XAUUSD", "test_xauusd"); OpenTest("GBPUSD", "test_gbpusd"); }
   char data[]; char result[]; string headers;
   int res = WebRequest("GET", SignalsURL, "", 5000, data, result, headers);
   if(res != 200) { Print("signals fetch failed: ", res, " err ", GetLastError()); ExpertRemove(); return INIT_SUCCEEDED; }
   string json = CharArrayToString(result);
   // split signal objects
   string parts[]; int n = StringSplit(json, '{', parts);
   for(int i = 1; i < n; i++) {
      string obj = parts[i];
      string symbol = JsonStr(obj, "symbol");
      string side = JsonStr(obj, "side");
      string tag = JsonStr(obj, "tag");
      double entry = JsonNum(obj, "entry"), tp = JsonNum(obj, "tp"), sl = JsonNum(obj, "sl");
      if(symbol == "" || entry <= 0) continue;
      // map bot symbols to MT5 names
      string sym = symbol;
      if(symbol == "XAU") sym = "XAUUSD"; else if(symbol == "XAG") sym = "XAGUSD";
      else sym = symbol + "USD";
      if(!SymbolSelect(sym, true)) { Print("symbol not available: ", sym); continue; }
      // already open with this tag?
      bool exists = false;
      for(int j = PositionsTotal() - 1; j >= 0; j--) {
         ulong ticket = PositionGetTicket(j);
         if(PositionGetInteger(POSITION_MAGIC) == Magic && PositionGetString(POSITION_COMMENT) == tag) exists = true;
      }
      if(exists) continue;
      double tickVal = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_VALUE);
      double tickSize = SymbolInfoDouble(sym, SYMBOL_TRADE_TICK_SIZE);
      double slDist = MathAbs(entry - sl);
      if(tickVal <= 0 || tickSize <= 0 || slDist <= 0) continue;
      double lot = RiskUSD / (slDist / tickSize * tickVal);
      double minLot = SymbolInfoDouble(sym, SYMBOL_VOLUME_MIN);
      double step = SymbolInfoDouble(sym, SYMBOL_VOLUME_STEP);
      lot = MathMax(minLot, MathFloor(lot / step) * step);
      MqlTradeRequest req; MqlTradeResult tres;
      ZeroMemory(req); ZeroMemory(tres);
      req.action = TRADE_ACTION_DEAL; req.symbol = sym; req.volume = lot;
      req.type = (side == "LONG") ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
      req.price = (side == "LONG") ? SymbolInfoDouble(sym, SYMBOL_ASK) : SymbolInfoDouble(sym, SYMBOL_BID);
      req.tp = tp; req.sl = sl; req.magic = Magic; req.comment = tag;
      req.deviation = 50; req.type_filling = ORDER_FILLING_IOC;
      if(!OrderSend(req, tres)) Print("order failed ", sym, " ", GetLastError(), " ", tres.retcode);
      else Print("opened ", sym, " ", side, " lot ", lot, " tag ", tag);
   }
   ExpertRemove();
   return INIT_SUCCEEDED;
}
void OnTick() {}
