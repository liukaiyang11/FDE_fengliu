// 教学用内存模型。所有上下文和业务记录均为虚构数据。
export const request = {quote_id:'Q-217', revision:3, operation_id:'op-017'};
export const context = {tenant:'A', entity:'E', actor:'Lin', allowed:true};
export const quote = {id:'Q-217', revision:3, approved:3, customer:'C-047',
  sku:'P-08', boxes:12, perBox:12, priceFenPerBox:8900, available:150, age:40};
export function adapt(d, vendor){
  if(vendor==='A') return {ExtRef:d.ref, Customer:d.customer, Item:d.sku,
    Qty:d.boxes, Unit:'BOX', TaxIncludedFen:d.totalFen};
  if(vendor==='B') return {reference:d.ref, client:d.customer, product:d.sku,
    quantity:d.pieces, unit:'EA', amount_fen:d.totalFen};
  throw Error('Unsupported vendor');
}
const same=(a,b)=>Object.keys(a).every(k=>a[k]===b[k]) &&
  Object.keys(a).length===Object.keys(b).length;
export class Demo {
  constructor(vendor='A'){
    this.vendor=vendor; this.ops=new Map(); this.erp=new Map(); this.writes=0;
  }
  act(r=request,c=context,q=quote,fault='none'){
    if(!c.allowed||c.tenant!=='A'||c.entity!=='E'||c.actor!=='Lin') return 'DENIED';
    if(!r || Object.keys(r).sort().join(',')!=='operation_id,quote_id,revision'
        || typeof r.operation_id!=='string'|| !/^op-[0-9]{3}$/.test(r.operation_id)
        || typeof r.quote_id!=='string'|| !/^Q-[0-9]{3}$/.test(r.quote_id)
        || !Number.isSafeInteger(r.revision) || r.revision<1) return 'INVALID';
    const op=JSON.stringify([c.tenant,c.entity,c.actor,'draft',r.operation_id]);
    const intent=JSON.stringify([r.quote_id,r.revision]);
    const old=this.ops.get(op);
    if(old){
      if(old.intent!==intent) return 'CONFLICT';
      return this.check(old,fault);
    }
    if(r.quote_id!==q.id || r.revision!==q.revision || q.approved!==q.revision)
      return 'REAPPROVAL';
    if(![q.perBox,q.boxes,q.priceFenPerBox].every(x=>Number.isSafeInteger(x)&&x>0)
      || ![q.sku,q.customer].every(x=>typeof x==='string'&&x.length>0)) return 'INVALID';
    const pieces=q.perBox*q.boxes, totalFen=q.boxes*q.priceFenPerBox;
    if(![pieces,totalFen].every(Number.isSafeInteger)) return 'INVALID';
    if(!Number.isFinite(q.age)||q.age<0||q.age>60||!Number.isSafeInteger(q.available)
      ||q.available<0) return 'UNVERIFIED';
    if(pieces>q.available) return 'SHORT';
    const ref=[c.tenant,c.entity,q.id,q.revision].join('/');
    const draft={ref,customer:q.customer,sku:q.sku,boxes:q.boxes,pieces,totalFen};
    const payload=adapt(draft,this.vendor);
    const record={intent,draft,state:'PENDING'};
    this.ops.set(op,record);
    if(fault==='before') return 'PENDING';
    // 模拟 ERP 对外部业务号的原子唯一约束，单线程下同步执行。
    if(!this.erp.has(ref)){
      this.erp.set(ref,{id:'D-'+(318+this.writes++),draft:{...draft},payload});
    }
    if(fault==='lost') return 'PENDING';
    return this.check(record,fault);
  }
  check(record,fault='none'){
    const saved=this.erp.get(record.draft.ref);
    if(record.state==='REVIEW') return 'REVIEW';
    if(record.state.startsWith('CREATED')) return record.state;
    if(fault==='invisible'||!saved) return record.state='PENDING';
    if(!same(saved.draft,record.draft)) return record.state='REVIEW';
    return record.state='CREATED '+saved.id;
  }
}
