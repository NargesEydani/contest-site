const{init}=require("./_db");
const crypto=require("crypto");
const h=s=>crypto.createHash("sha256").update(String(s)).digest();
module.exports=async(req,res)=>{
if(req.method!=="POST")return res.status(405).json({error:"method"});
try{const pw=process.env.ADMIN_PASSWORD;
if(!pw||!crypto.timingSafeEqual(h((req.body||{}).password||""),h(pw))){await new Promise(r=>setTimeout(r,800));return res.status(401).json({error:"auth"})}
const d=await init();
const r=await d.execute("SELECT p.id,p.name,p.sid,p.phone,p.field,p.day,COALESCE(SUM(s.points),0) AS pts,COUNT(s.qid) AS solved,COALESCE(MAX(s.ts),0) AS last FROM participants p LEFT JOIN scores s ON s.pid=p.id GROUP BY p.id ORDER BY p.day DESC,pts DESC,solved DESC,last ASC");
res.status(200).json({participants:r.rows.map(x=>({id:x.id,name:x.name,sid:x.sid,phone:x.phone,field:x.field,day:x.day,pts:Number(x.pts),solved:Number(x.solved)}))})}catch(e){res.status(500).json({error:"server"})}};
