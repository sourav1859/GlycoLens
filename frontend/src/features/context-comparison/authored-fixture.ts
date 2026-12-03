// Deliberately authored test data, never copied from a person or provider.
import type { Level,Preview,SavedComparison } from "./contracts";
export function authoredComparison():SavedComparison{
 const origin="2026-01-02T12:00:00+00:00";
 const variants=(["C0","C1","C2","C3"] as Level[]).map((context,i)=>({id:`variant-${i}`,definition:{key:`key-${i}`,option:"chronos",context,origin,reason:null,identity:{experiment:"frozen_context",history_samples:24,model_id:"authored",model_version:"test-1",interval_kind:"model_quantiles"},feature_inputs:["glucose"],meal_inputs_used:i>1},state:"READY",error_code:null,attempt_count:0,response:null}));
 return {id:"authored-request",state:"READY",created_at:origin,review:{schema_version:"context-comparison-1",timezone:"America/New_York",source:{id:"authored-source",mode:"simulation",clock_at:origin},limitations:["Authored research fixture"]},groups:[{id:"group-0",ordinal:0,input:{ordinal:0,origin,meals:[{id:"meal-0",name:"Authored dinner",meal_type:"dinner",revision:1,recorded_at:origin,consumed_at:origin,carbs_g:40}],totals:{calories:300,carbs_g:40,protein_g:12,fat_g:8,fiber_g:3}}}],variants,links:variants.map(v=>({group_id:"group-0",variant_id:v.id}))};
}
export function succeededComparison():SavedComparison{
 const value=authoredComparison();value.state="SUCCEEDED";
 for(const v of value.variants){v.state="SUCCEEDED";v.attempt_count=1;v.response={schema_version:"context-comparison-1",context:v.definition.context,origin:v.definition.origin,unit:"mg/dL",interval_kind:"model_quantiles",history:Array.from({length:24},(_,i)=>({at:new Date(Date.parse(v.definition.origin)-(23-i)*300000).toISOString(),value:120})),forecast:Array.from({length:24},(_,i)=>({minute:(i+1)*5,q10_mg_dl:90,q50_mg_dl:100,q90_mg_dl:110})),latency_ms:1,accuracy_status:"NO_MATCHED_OUTCOME",limitations:["Authored estimates"]};}
 return value;
}
export function authoredPreview():Preview{
 const value=authoredComparison();return {schema_version:"context-comparison-1",digest:"a".repeat(64),review:{timezone:value.review.timezone,source:value.review.source,groups:value.groups.map(g=>g.input),variants:value.variants.map(v=>v.definition),limitations:value.review.limitations}};
}
