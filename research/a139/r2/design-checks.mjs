// A139 r2: design checks, not observed model performance.
export function precision(recall, fpr, prevalence) {
  if (![recall,fpr,prevalence].every(x=>Number.isFinite(x)&&x>=0&&x<=1)) throw Error("rate");
  const d=recall*prevalence+fpr*(1-prevalence);
  return d===0?null:recall*prevalence/d;
}
export function zeroEventUpper(n, alpha=0.05) {
  if (!Number.isSafeInteger(n)||n<1||!(alpha>0&&alpha<1)) throw Error("arguments");
  return -Math.expm1(Math.log(alpha)/n);
}
export function zeroEventMinimum(margin=0.001, alpha=0.05, comparisons=1) {
  if (!(margin>0&&margin<1&&alpha>0&&alpha<1)||!Number.isSafeInteger(comparisons)||comparisons<1) throw Error("arguments");
  return Math.ceil(Math.log(alpha/comparisons)/Math.log1p(-margin));
}
export function falseAlbums(n,prevalence,recall,fpr) {
  if (!Number.isSafeInteger(n)||n<1) throw Error("n");
  const p=precision(recall,fpr,prevalence);
  return {true_positive:n*prevalence*recall,false_positive:n*(1-prevalence)*fpr,precision:p};
}
