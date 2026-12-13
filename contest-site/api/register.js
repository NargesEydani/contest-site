const{init}=require("./_db");
const cl=(v,n)=>String(v==null?"":v).trim().slice(0,n);
module.exports=async(req,res)=>{
if(req.method!=="POST")return res.status(405).json({error:"method"});
try{const b=req.body||{},sid=cl(b.sid,20),day=cl(b.day,10),fn=cl(b.fn,40),ln=cl(b.ln,40);
if(!/^\d{5,14}$/.test(sid)||!/^\d{4}-\d{2}-\d{2}$/.test(day)||fn.length<2||ln.length<2)return res.status(400).json({error:"invalid"});
const d=await init();
await d.execute({sql:"INSERT INTO participants(id,name,sid,phone,field,day,created_at) VALUES(?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET name=excluded.name,phone=excluded.phone,field=excluded.field",args:[day+"|"+sid,fn+" "+ln,sid,cl(b.ph,16),cl(b.fl,60),day,Date.now()]});
res.status(200).json({ok:true})}catch(e){res.status(500).json({error:"server"})}};
