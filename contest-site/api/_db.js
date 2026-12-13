const{createClient}=require("@libsql/client");
let c,ready;
function db(){if(!c)c=createClient({url:process.env.TURSO_DATABASE_URL,authToken:process.env.TURSO_AUTH_TOKEN});return c}
async function init(){const d=db();if(!ready)ready=d.batch(["CREATE TABLE IF NOT EXISTS participants(id TEXT PRIMARY KEY,name TEXT,sid TEXT,phone TEXT,field TEXT,day TEXT,created_at INTEGER)","CREATE TABLE IF NOT EXISTS scores(pid TEXT,qid INTEGER,points INTEGER,ts INTEGER,PRIMARY KEY(pid,qid))"]);try{await ready}catch(e){ready=null;throw e}return d}
module.exports={init};
