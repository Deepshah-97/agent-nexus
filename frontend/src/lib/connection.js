import {createClient} from "@supabase/supabase-js";
const env=import.meta.env;
function secureUrl(value){try{const u=new URL(value);return u.protocol==="https:"|| (u.protocol==="http:"&&["localhost","127.0.0.1"].includes(u.hostname))?u.href.replace(/\/$/,""):"";}catch{return "";}}
export const apiUrl=secureUrl(env.VITE_API_URL);
const supabaseUrl=secureUrl(env.VITE_SUPABASE_URL);
const publicKey=env.VITE_SUPABASE_PUBLISHABLE_KEY||"";
export const configured=Boolean(apiUrl&&supabaseUrl&&publicKey);
export const supabase=configured?createClient(supabaseUrl,publicKey,{auth:{persistSession:false,autoRefreshToken:true,detectSessionInUrl:true,flowType:"implicit"}}):null;
export async function callApi(token,path,method="GET",body,signal){
 const response=await fetch(apiUrl+path,{method,headers:{Authorization:"Bearer "+token,"Content-Type":"application/json"},body:body===undefined?undefined:JSON.stringify(body),cache:"no-store",signal});
 if(!response.ok){const error=new Error(({401:"Session expired. Sign in again.",403:"Access denied.",404:"Resource not found.",409:"Configuration conflict or missing connection. Reload and check settings.",422:"Invalid request or unapproved model.",429:"Request limit reached.",503:"Service disabled or unavailable."})[response.status]||"Request failed.");error.status=response.status;throw error;}
 return response.status===204?null:response.json();
}
export async function allPages(request,path){
 const result=[];for(let offset=0;offset<10000;offset+=100){const page=await request(path+(path.includes("?")?"&":"?")+"limit=100&offset="+offset);result.push(...page);if(page.length<100)return result;}throw Error("Result exceeds dashboard capacity.");
}
