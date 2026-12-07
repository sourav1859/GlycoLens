export const macroReferenceSource="https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables/reference-values-macronutrients.html";
export const macroReferencePolicy="adult-50-20-30-fiber14-v1";
export function macroReference(calories:number|undefined){
 if(calories===undefined||!Number.isFinite(calories)||calories<=0||calories>10000)return null;
 const round=(value:number)=>Math.round(value*10+Number.EPSILON)/10;
 const values={carbs_g:round(calories/8),protein_g:round(calories/20),fat_g:round(calories/30),fiber_g:round(calories*.014)};
 return Object.values(values).every(v=>v>0)?values:null;
}
