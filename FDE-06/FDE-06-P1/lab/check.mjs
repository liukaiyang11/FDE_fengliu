import {Demo, request as r, context as c, quote as q} from './connector.mjs';
import {test} from 'node:test';
import {strict as a} from 'node:assert';
const ok='CREATED D-318';
for (const [name,req,ctx,data,state] of [
 ['无权操作',r,{...c,allowed:false},q,'DENIED'],
 ['跨法人',r,{...c,entity:'F'},q,'DENIED'],
 ['不接受模型额外传价',{...r,price:9},c,q,'INVALID'],
 ['审批版本不一致',r,c,{...q,approved:2},'REAPPROVAL'],
 ['库存过期',r,c,{...q,age:65},'UNVERIFIED'],
 ['数量空缺',r,c,{...q,available:null},'UNVERIFIED'],
 ['零库存',r,c,{...q,available:0},'SHORT'],
 ['换算比非法',r,c,{...q,perBox:0},'INVALID']
]) test(name,()=>{const d=new Demo();a.equal(d.act(req,ctx,data),state);a.equal(d.writes,0)});
test('写后丢回执，原号找回',()=>{const d=new Demo();a.equal(d.act(r,c,q,'lost'),'PENDING');a.equal(d.writes,1);a.equal(d.act(),ok);a.equal(d.writes,1)});
test('重复点击与新操作号仍只建一张',()=>{const d=new Demo();a.equal(d.act(),ok);a.equal(d.act(),ok);a.equal(d.act({...r,operation_id:'op-018'}),ok);a.equal(d.erp.size,1)});
test('同号异参',()=>{const d=new Demo();d.act();a.equal(d.act({...r,revision:4}),'CONFLICT');a.equal(d.writes,1)});
test('未写入且未知，不自动补写',()=>{const d=new Demo();a.equal(d.act(r,c,q,'before'),'PENDING');a.equal(d.act(),'PENDING');a.equal(d.writes,0)});
test('暂不可见仍保持待核对',()=>{const d=new Demo();d.act(r,c,q,'lost');a.equal(d.act(r,c,q,'invisible'),'PENDING');a.equal(d.act(),ok);a.equal(d.writes,1)});
test('旧结果也要检查当前权限',()=>{const d=new Demo();d.act();a.equal(d.act(r,{...c,allowed:false}),'DENIED')});
test('回查内容不符转人工',()=>{const d=new Demo();d.act(r,c,q,'lost');d.erp.get('A/E/Q-217/3').draft.pieces=120;a.equal(d.act(),'REVIEW');a.equal(d.writes,1)});
test('两个厂商的单位不同，金额相同',()=>{const x=new Demo(),y=new Demo('B');x.act();y.act();const l=x.erp.get('A/E/Q-217/3').payload,h=y.erp.get('A/E/Q-217/3').payload;a.deepEqual([l.Qty,l.Unit,h.quantity,h.unit],[12,'BOX',144,'EA']);a.equal(l.TaxIncludedFen,106800);a.equal(l.TaxIncludedFen,h.amount_fen)});
