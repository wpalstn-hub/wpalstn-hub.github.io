// 종합소득세 납부/환급 추정 (사업소득만 있는 경우). 판매 시트의 [세금예측] 탭과 같은 공식.
// 세율: 소득세법 제55조 기본세율 (2023년 귀속분 이후).
(function (root) {
  const BRACKETS = [
    [0, 0.06, 0],
    [14000000, 0.15, 1260000],
    [50000000, 0.24, 5760000],
    [88000000, 0.35, 15440000],
    [150000000, 0.38, 19940000],
    [300000000, 0.40, 25940000],
    [500000000, 0.42, 35940000],
    [1000000000, 0.45, 65940000],
  ];
  const floor10 = (x) => Math.floor(x / 10) * 10;

  function progressiveTax(base) {
    for (let i = BRACKETS.length - 1; i >= 0; i--) {
      const [lo, rate, deduction] = BRACKETS[i];
      if (base >= lo) return Math.max(0, Math.round(base * rate - deduction));
    }
    return 0;
  }

  function settle(income, expense, o) {
    const businessIncome = Math.max(0, income - expense);
    const deductions = o.people * 1500000 + o.pension + o.umbrella + o.otherDeduction;
    const base = Math.max(0, businessIncome - deductions);
    const computed = progressiveTax(base);
    const decided = computed - Math.min(computed, o.taxCredit);
    const local = floor10(decided * 0.1);
    const total = decided + local;
    return {
      expense, businessIncome, deductions, base, computed, decided, local, total,
      balance: total - o.withheldTotal, // + 추가 납부, - 환급
    };
  }

  function estimate(input) {
    const o = Object.assign(
      { income: 0, expense: 0, simpleRate: 0.641, people: 1, pension: 0, umbrella: 0,
        otherDeduction: 0, taxCredit: 70000, withholdingRate: 0.03, withheldOverride: null },
      input
    );
    const withheldIncome = floor10(o.income * o.withholdingRate);
    const withheldLocal = floor10(withheldIncome * 0.1);
    o.withheldTotal = o.withheldOverride != null ? o.withheldOverride : withheldIncome + withheldLocal;
    const ledger = settle(o.income, o.expense, o);
    const simple = settle(o.income, Math.round(o.income * o.simpleRate), o);
    return { withheld: o.withheldTotal, ledger, simple };
  }

  const api = { estimate, progressiveTax };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.TaxCalc = api;
})(typeof window !== "undefined" ? window : globalThis);
