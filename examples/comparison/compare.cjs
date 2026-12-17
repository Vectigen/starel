// Independent browser implementation of tierra.paired.v1. No DOM or network calls.
const Paired = (() => {
  const header = "arm,panel,state,draw,truth,estimate,lower,upper,accepted";
  const metrics = ["mae", "yield", "miss", "acceptance", "width"];
  const limit = 16 * 1024 ** 2;
  const zero = () => metrics.map(() => 0);
  const num = /^[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?$/;

  function fields(line, lineNo) {
    const row = [];
    let text = "", quoted = false, ended = false;
    for (let i = 0; i < line.length; i++) {
      const c = line[i];
      if (quoted) {
        if (c === '"' && line[i + 1] === '"') { text += '"'; i++; }
        else if (c === '"') { quoted = false; ended = true; }
        else text += c;
      } else if (c === ",") { row.push(text); text = ""; ended = false; }
      else if (ended) throw Error("Unexpected text after quote on line " + lineNo);
      else if (c === '"') {
        if (text) throw Error("Quote inside an unquoted field on line " + lineNo);
        quoted = true;
      } else text += c;
    }
    if (quoted) throw Error("Unclosed quotation mark on line " + lineNo);
    return [...row, text];
  }

  function parse(csv) {
    if (new TextEncoder().encode(csv).length > limit) throw Error("File exceeds 16 MiB.");
    const lines = csv.replace(/^\uFEFF/, "").split(/\r\n|\n|\r/);
    const first = fields(lines.shift(), 1);
    if (first.length !== 9 || first.join(",") !== header)
      throw Error("Use the nine columns from the template, in the same order.");
    const arms = new Set(), panels = new Set(), states = new Map();
    let rows = 0;
    for (let i = 0; i < lines.length; i++) {
      if (!lines[i]) continue;
      const index = i + 2, row = fields(lines[i], index);
      const fail = msg => { throw Error("Line " + index + " — " + msg); };
      if (row.length !== 9 || !["0","1"].includes(row[8]))
        fail("Use nine columns and an accepted flag of 0 or 1.");
      const [arm, panel, state, draw] = row;
      if (row.slice(0,4).some(s => !s || s.trim() !== s || /[\x00-\x1f\x7f]/.test(s)))
        fail("Use non-empty IDs without surrounding spaces.");
      const [truth, estimate, lo, hi] = row.slice(4,8).map(s => {
        if (!num.test(s) || !(Math.abs(+s) <= 1e100))
          fail("Use finite decimal numbers of magnitude ≤ 1e100.");
        return +s;
      });
      if (lo > hi) fail("Lower bound exceeds upper bound.");
      arms.add(arm);
      panels.add(panel);
      if (panels.size > 2) fail("Choose exactly two panels.");
      if (!states.has(state)) states.set(state, {truth, draws:new Map()});
      const record = states.get(state);
      if (record.truth !== truth) fail("Truth changed for the same physical state.");
      if (!record.draws.has(draw)) record.draws.set(draw, new Map());
      const methods = record.draws.get(draw);
      if (!methods.has(arm)) methods.set(arm, new Map());
      if (methods.get(arm).has(panel)) fail("Repeated prediction for this method, panel, state and draw.");
      const a = +row[8], hit = a * (lo <= truth && truth <= hi);
      methods.get(arm).set(panel, [Math.abs(estimate - truth), hit, a-hit, a, hi-lo,estimate]);
      rows++;
    }
    if (panels.size !== 2 || arms.size < 2 || states.size < 2)
      throw Error("Supply two panels, at least two methods and at least two physical states.");
    const draws = states.values().next().value.draws.size;
    if (rows !== arms.size * 2 * states.size * draws ||
        [...states.values()].some(s => s.draws.size !== draws))
      throw Error("Missing predictions or unequal draw counts. Match each state and draw across every method and panel.");
    return {states, panels:[...panels], arms:[...arms], rows, draws};
  }

  function root(a,b) {
    if (a===0 && b===0) return {kind:"tie", fraction:null};
    if (a===0 || b===0) return {kind:"endpoint", fraction:a===0 ? 0 : 1};
    if ((a<0)===(b<0)) return {kind:a<0 ? "lower":"higher",fraction:null};
    return {kind:"crossing", fraction:a/(a-b)};
  }

  // Sum both sides of each omitted state separately to avoid subtracting a dominant term.
  function sums(x) {
    let total = 0, tail = 0;
    const omitted = x.map(v => { const old = total; total += v; return old; });
    for (let i=x.length-1;i>=0;i--) { omitted[i] += tail; tail += x[i]; }
    return {total,omitted};
  }

  function crossing(rows,i) {
    const [a,b] = rows.map(side => sums(side.map(row => row[i])));
    let lo=1,hi=0,none=0;
    a.omitted.forEach((v,j) => {
      const p = root(v,b.omitted[j]).fraction;
      if (p === null) none++;
      else {lo = Math.min(p,lo); hi = Math.max(p,hi);}
    });
    return {...root(a.total,b.total), deletion_range:lo>hi ? null:[lo,hi], no_unique_root:none};
  }

  function describe(v) {
    return {...Object.fromEntries(metrics.map((name,i)=>[name,v[i]])),
            conditional_coverage:v[3] ? v[1]/v[3] : null};
  }

  function analyse(data,base,test,second) {
    if (base===test || ![base,test].every(a=>data.arms.includes(a)) || !data.panels.includes(second))
      throw Error("Choose two different methods and an existing panel.");
    const panels = [data.panels.find(p=>p!==second),second];
    const methods = [base,test].map(name=>({name,endpoints:[]}));
    for (const method of methods) {
      let change=0;
      for(const state of data.states.values()) {
        for(const draw of state.draws.values()) {
          const m=draw.get(method.name);
          change+=Math.abs(m.get(panels[0])[5]-m.get(panels[1])[5]);
        }
      }
      method.mean_paired_change=change/(data.states.size*data.draws);
    }
    const delta = panels.map(panel => {
      const totals = [zero(),zero()], changes = [];
      for (const {draws} of data.states.values()) {
        const change = zero();
        for (const draw of draws.values()) {
          const v = methods.map(m => draw.get(m.name).get(panel));
          for (let i=0;i<metrics.length;i++) {
            totals[0][i] += v[0][i]; totals[1][i] += v[1][i];
            change[i] += v[1][i]-v[0][i];
          }
        }
        changes.push(change);
      }
      methods.forEach((m,i)=>m.endpoints.push(describe(totals[i].map(v=>v/(data.states.size*data.draws)))));
      return changes;
    });
    const crossings = Object.fromEntries(metrics.map((k,i)=>[k,crossing(delta,i)]));
    return (fraction,unit="",sha256=null) => {
      if (!Number.isFinite(fraction) || fraction<0 || fraction>1) throw Error("Invalid panel fraction.");
      const [baseline,candidate] = methods.map(m=>{
        const [a,b]=m.endpoints;
        return {...m,mixed:describe(metrics.map(k=>(1-fraction)*a[k]+fraction*b[k]))};
      });
      return {schema:"tierra.paired.v1",sha256,unit,panels,fraction,states:data.states.size,
              draws:data.draws,rows:data.rows,baseline,candidate,crossings};
    };
  }
  return {parse,analyse,header,limit};
})();
if (typeof module !== "undefined") module.exports = Paired;
