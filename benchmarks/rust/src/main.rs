use geo::{Contains, LineString, Point, Polygon};
fn main(){
 let size=2000usize; let vals:Vec<f64>=(0..size*size).map(|i|(i%1000)as f64/1000.0).collect();
 let mut total=0.0;
 for k in 0..500usize{
  let x0=(k%100)as f64*800.0; let y0=((k/100)%80)as f64*1000.0;
  let poly=Polygon::new(LineString::from(vec![(x0,y0),(x0+400.0,y0),(x0+400.0,y0+400.0),(x0,y0+400.0),(x0,y0)]),vec![]);
  let c0=(x0/10.0)as usize; let c1=(((x0+400.0)/10.0)as usize).min(size);
  let r1=size.saturating_sub((y0/10.0)as usize); let r0=size.saturating_sub(((y0+400.0)/10.0)as usize);
  let (mut sum,mut n)=(0.0,0u64);
  for r in r0..r1{for c in c0..c1{
   let p=Point::new(c as f64*10.0+5.0,(size-r)as f64*10.0-5.0);
   if poly.contains(&p){sum+=vals[r*size+c];n+=1;}
  }}
  if n>0{total+=sum/n as f64;}
 }
 println!("{{\"bench\":\"geo-zonal\",\"checksum\":{}}}",total);
}
