import React, {useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';
const h = React.createElement;
const money = n => new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR'}).format(Number(n));
async function api(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  return response.json();
}
function App() {
  const [products,setProducts]=useState([]), [orders,setOrders]=useState([]), [message,setMessage]=useState('Loading catalog…'), [busy,setBusy]=useState(false);
  async function refresh(){const [p,o]=await Promise.all([api('/api/products'),api('/api/orders')]);setProducts(p);setOrders(o);}
  useEffect(()=>{refresh().then(()=>setMessage('Store ready')).catch(e=>setMessage(e.message));},[]);
  async function buy(id){setBusy(true);try{const order=await api('/api/orders',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({product_id:id,quantity:1})});setMessage(`Order #${order.id} created`);await refresh();}catch(e){setMessage(e.message);}finally{setBusy(false);}}
  return h(React.Fragment,null,
    h('header',null,h('h1',null,'CloudKart'),h('p',null,'Training store · Release 1.0.0')),
    h('main',null,h('p',{className:'status',role:'status'},message),h('h2',null,'Product catalog'),
      h('section',{className:'grid'},products.map(p=>h('article',{key:p.id},h('h3',null,p.name),h('p',null,money(p.price)),h('button',{disabled:busy,onClick:()=>buy(p.id)},'Place order')))),
      h('h2',null,'Recent orders'),h('section',{className:'orders'},h('table',null,h('thead',null,h('tr',null,...['ID','Product','Quantity','Total'].map(x=>h('th',{key:x},x)))),h('tbody',null,orders.map(o=>h('tr',{key:o.id},h('td',null,o.id),h('td',null,o.product),h('td',null,o.quantity),h('td',null,money(o.total)))))))),
    h('footer',null,'Synthetic data only · No payments or real customer accounts'));
}
createRoot(document.getElementById('root')).render(h(App));
