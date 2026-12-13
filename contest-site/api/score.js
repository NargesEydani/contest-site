const{init}=require("./_db");
module.exports=async(req,res)=>{
if(req.method!=="POST")return res.status(405).json({error:"method"});
try{const b=req.body||{},pid=String(b.pid||""),qid=Number(b.qid),pts=Number(b.points),ts=Number(b.ts)||Date.now();
if(!/^\d{4}-\d{2}-\d{2}\|\d{5,14}$/.test(pid)||!Number.isInteger(qid)||qid<0||qid>199||!Number.isInteger(pts)||pts<0||pts>50)return res.status(400).json({error:"invalid"});
const d=await init();
const r=await d.execute({sql:"SELECT 1 FROM participants WHERE id=?",args:[pid]});
if(!r.rows.length)return res.status(404).json({error:"unknown"});
await d.execute({sql:"INSERT INTO scores(pid,qid,points,ts) VALUES(?,?,?,?) ON CONFLICT(pid,qid) DO UPDATE SET points=MAX(points,excluded.points)",args:[pid,qid,pts,ts]});
res.status(200).json({ok:true})}catch(e){res.status(500).json({error:"server"})}};
