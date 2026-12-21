export interface QwenMonthlySummary {
  month:string;
  calls:number;
  succeeded:number;
  failed:number;
  unknown:number;
  estimated_cost:number|null;
  known_cost_calls?:number;
  unknown_cost_calls?:number;
  zero_cost_calls?:number;
  models:Record<string,number>;
  usage:Record<string,number>;
}

export interface PathMapRow {
  from:string;
  to:string;
}

export function buildPathMap(rows:PathMapRow[]):{map:Record<string,string>;error:string}{
  const map:Record<string,string>={};
  for(const row of rows){
    const from=row.from.trim(),to=row.to.trim();
    if(!from&&!to)continue;
    if(!from||!to)return {map:{},error:'路径映射必须同时填写原路径与新路径前缀。'};
    map[from]=to;
  }
  return {map,error:''};
}

export function previewSignature(pkg:string,targetDataDir:string,pathMap:Record<string,string>):string{
  const sorted=Object.entries(pathMap).sort(([a],[b])=>a.localeCompare(b));
  return JSON.stringify([pkg.trim(),targetDataDir.trim(),sorted]);
}

export function formatMonthlyCost(row:Pick<QwenMonthlySummary,'estimated_cost'>):string{
  if(row.estimated_cost===null||row.estimated_cost===undefined)return '费用未知（不估算）';
  if(row.estimated_cost===0)return '0（明确零费用）';
  return String(Number(row.estimated_cost.toFixed(6)));
}
