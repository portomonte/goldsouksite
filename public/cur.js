/* Gold Souk site currency. One currency across the whole site: US dollars unless the visitor picks another,
   and then that choice follows them to every page (stored as gs-cur).
   - Any element with data-cur gets the currency code written into it.
   - Any element with data-aed="250" (a fixed dirham amount set by UAE rules) gets "(about $68)" appended
     in the visitor's currency, unless that currency is AED.
   - window.GSCUR.get() / .set(code) for page scripts; set() fires a 'gs-cur' event on document. */
(function(){
  var PEG={USD:1,AED:3.6725,SAR:3.75,QAR:3.64,BHD:.376,OMR:.3845};
  function get(){try{return localStorage.getItem('gs-cur')||'USD'}catch(e){return 'USD'}}
  function set(c){try{localStorage.setItem('gs-cur',c)}catch(e){}document.dispatchEvent(new CustomEvent('gs-cur',{detail:c}));paint()}
  function fmt(v,c){try{return new Intl.NumberFormat('en-GB',{style:'currency',currency:c,currencyDisplay:['USD','EUR','GBP','JPY'].indexOf(c)>-1?'symbol':'code',maximumFractionDigits:v>=100?0:2}).format(v).replace(/^US\$/,'$')}catch(e){return c+' '+v.toFixed(2)}}
  var rate=null,rateFor=null;
  function withRate(c,cb){if(PEG[c])return cb(PEG[c]);if(rateFor===c&&rate)return cb(rate);
    fetch('https://api.frankfurter.app/latest?from=USD&to='+c).then(function(r){return r.json()}).then(function(j){if(j&&j.rates&&j.rates[c]){rate=j.rates[c];rateFor=c;cb(rate)}}).catch(function(){})}
  function paint(){var c=get();
    document.querySelectorAll('[data-cur]').forEach(function(el){el.textContent=c==='USD'?'$':c});
    var els=document.querySelectorAll('[data-aed]');if(!els.length)return;
    if(c==='AED'){els.forEach(function(el){el.textContent=''});return}
    withRate(c,function(r){els.forEach(function(el){var v=+el.getAttribute('data-aed')/PEG.AED*r;el.textContent=' (about '+fmt(v,c)+')'})})}
  window.GSCUR={get:get,set:set,fmt:fmt};
  addEventListener('storage',function(e){if(e.key==='gs-cur')paint()});
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',paint);else paint();
})();
