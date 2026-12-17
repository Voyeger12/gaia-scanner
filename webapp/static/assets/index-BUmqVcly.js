(function(){let e=document.createElement(`link`).relList;if(e&&e.supports&&e.supports(`modulepreload`))return;for(let e of document.querySelectorAll(`link[rel="modulepreload"]`))n(e);new MutationObserver(e=>{for(let t of e)if(t.type===`childList`)for(let e of t.addedNodes)e.tagName===`LINK`&&e.rel===`modulepreload`&&n(e)}).observe(document,{childList:!0,subtree:!0});function t(e){let t={};return e.integrity&&(t.integrity=e.integrity),e.referrerPolicy&&(t.referrerPolicy=e.referrerPolicy),t.credentials=e.crossOrigin===`use-credentials`?`include`:e.crossOrigin===`anonymous`?`omit`:`same-origin`,t}function n(e){if(e.ep)return;e.ep=!0;let n=t(e);fetch(e.href,n)}})();var e={LEFT:0,MIDDLE:1,RIGHT:2,ROTATE:0,DOLLY:1,PAN:2},t={ROTATE:0,PAN:1,DOLLY_PAN:2,DOLLY_ROTATE:3},n=1e3,r=1001,i=1002,a=1003,o=1004,s=1005,c=1006,l=1007,u=1008,d=1009,f=1010,p=1011,m=1012,h=1013,g=1014,_=1015,v=1016,y=1017,b=1018,x=1020,S=35902,C=35899,w=1021,T=1022,E=1023,D=1026,O=1027,k=1028,A=1029,ee=1030,te=1031,ne=1033,j=33776,re=33777,M=33778,ie=33779,ae=35840,oe=35841,se=35842,ce=35843,le=36196,ue=37492,N=37496,de=37488,fe=37489,pe=37490,me=37491,he=37808,ge=37809,_e=37810,ve=37811,ye=37812,be=37813,xe=37814,Se=37815,Ce=37816,we=37817,Te=37818,Ee=37819,De=37820,Oe=37821,ke=36492,Ae=36494,je=36495,Me=36283,Ne=36284,Pe=36285,Fe=36286,P=2300,Ie=2301,Le=2302,Re=2303,F=2400,ze=2401,I=2402,Be=3200,Ve=`srgb`,He=`srgb-linear`,Ue=`linear`,We=`srgb`,Ge=7680,Ke=35044,qe=`300 es`,Je=2e3;function Ye(e){for(let t=e.length-1;t>=0;--t)if(e[t]>=65535)return!0;return!1}function Xe(e){return ArrayBuffer.isView(e)&&!(e instanceof DataView)}function Ze(e){return document.createElementNS(`http://www.w3.org/1999/xhtml`,e)}function Qe(){let e=Ze(`canvas`);return e.style.display=`block`,e}var $e={};function et(...e){let t=`THREE.`+e.shift();console.log(t,...e)}function tt(e){let t=e[0];if(typeof t==`string`&&t.startsWith(`TSL:`)){let t=e[1];t&&t.isStackTrace?e[0]+=` `+t.getLocation():e[1]=`Stack trace not available. Enable "THREE.Node.captureStackTrace" to capture stack traces.`}return e}function L(...e){e=tt(e);let t=`THREE.`+e.shift();{let n=e[0];n&&n.isStackTrace?console.warn(n.getError(t)):console.warn(t,...e)}}function R(...e){e=tt(e);let t=`THREE.`+e.shift();{let n=e[0];n&&n.isStackTrace?console.error(n.getError(t)):console.error(t,...e)}}function nt(...e){let t=e.join(` `);t in $e||($e[t]=!0,L(...e))}function rt(e,t,n){return new Promise(function(r,i){function a(){switch(e.clientWaitSync(t,e.SYNC_FLUSH_COMMANDS_BIT,0)){case e.WAIT_FAILED:i();break;case e.TIMEOUT_EXPIRED:setTimeout(a,n);break;default:r()}}setTimeout(a,n)})}var it={0:0,2:6,4:4,3:5,1:1,6:2,7:7,5:3},at=class{addEventListener(e,t){this._listeners===void 0&&(this._listeners={});let n=this._listeners;n[e]===void 0&&(n[e]=[]),n[e].indexOf(t)===-1&&n[e].push(t)}hasEventListener(e,t){let n=this._listeners;return n!==void 0&&n[e]!==void 0&&n[e].indexOf(t)!==-1}removeEventListener(e,t){let n=this._listeners;if(n===void 0)return;let r=n[e];if(r!==void 0){let e=r.indexOf(t);e!==-1&&r.splice(e,1)}}dispatchEvent(e){let t=this._listeners;if(t===void 0)return;let n=t[e.type];if(n!==void 0){e.target=this;let t=n.slice(0);for(let n=0,r=t.length;n<r;n++)t[n].call(this,e);e.target=null}}},ot=`00.01.02.03.04.05.06.07.08.09.0a.0b.0c.0d.0e.0f.10.11.12.13.14.15.16.17.18.19.1a.1b.1c.1d.1e.1f.20.21.22.23.24.25.26.27.28.29.2a.2b.2c.2d.2e.2f.30.31.32.33.34.35.36.37.38.39.3a.3b.3c.3d.3e.3f.40.41.42.43.44.45.46.47.48.49.4a.4b.4c.4d.4e.4f.50.51.52.53.54.55.56.57.58.59.5a.5b.5c.5d.5e.5f.60.61.62.63.64.65.66.67.68.69.6a.6b.6c.6d.6e.6f.70.71.72.73.74.75.76.77.78.79.7a.7b.7c.7d.7e.7f.80.81.82.83.84.85.86.87.88.89.8a.8b.8c.8d.8e.8f.90.91.92.93.94.95.96.97.98.99.9a.9b.9c.9d.9e.9f.a0.a1.a2.a3.a4.a5.a6.a7.a8.a9.aa.ab.ac.ad.ae.af.b0.b1.b2.b3.b4.b5.b6.b7.b8.b9.ba.bb.bc.bd.be.bf.c0.c1.c2.c3.c4.c5.c6.c7.c8.c9.ca.cb.cc.cd.ce.cf.d0.d1.d2.d3.d4.d5.d6.d7.d8.d9.da.db.dc.dd.de.df.e0.e1.e2.e3.e4.e5.e6.e7.e8.e9.ea.eb.ec.ed.ee.ef.f0.f1.f2.f3.f4.f5.f6.f7.f8.f9.fa.fb.fc.fd.fe.ff`.split(`.`),st=1234567,ct=Math.PI/180,lt=180/Math.PI;function ut(){let e=Math.random()*0xffffffff|0,t=Math.random()*0xffffffff|0,n=Math.random()*0xffffffff|0,r=Math.random()*0xffffffff|0;return(ot[e&255]+ot[e>>8&255]+ot[e>>16&255]+ot[e>>24&255]+`-`+ot[t&255]+ot[t>>8&255]+`-`+ot[t>>16&15|64]+ot[t>>24&255]+`-`+ot[n&63|128]+ot[n>>8&255]+`-`+ot[n>>16&255]+ot[n>>24&255]+ot[r&255]+ot[r>>8&255]+ot[r>>16&255]+ot[r>>24&255]).toLowerCase()}function z(e,t,n){return Math.max(t,Math.min(n,e))}function dt(e,t){return(e%t+t)%t}function ft(e,t,n,r,i){return r+(e-t)*(i-r)/(n-t)}function pt(e,t,n){return e===t?0:(n-e)/(t-e)}function mt(e,t,n){return(1-n)*e+n*t}function ht(e,t,n,r){return mt(e,t,1-Math.exp(-n*r))}function gt(e,t=1){return t-Math.abs(dt(e,t*2)-t)}function _t(e,t,n){return e<=t?0:e>=n?1:(e=(e-t)/(n-t),e*e*(3-2*e))}function vt(e,t,n){return e<=t?0:e>=n?1:(e=(e-t)/(n-t),e*e*e*(e*(e*6-15)+10))}function yt(e,t){return e+Math.floor(Math.random()*(t-e+1))}function bt(e,t){return e+Math.random()*(t-e)}function xt(e){return e*(.5-Math.random())}function St(e){e!==void 0&&(st=e);let t=st+=0x6d2b79f5;return t=Math.imul(t^t>>>15,t|1),t^=t+Math.imul(t^t>>>7,t|61),((t^t>>>14)>>>0)/4294967296}function Ct(e){return e*ct}function wt(e){return e*lt}function Tt(e){return e>0&&Number.isInteger(e)&&2**Math.round(Math.log2(e))===e}function Et(e){return 2**Math.ceil(Math.log(e)/Math.LN2)}function Dt(e){return 2**Math.floor(Math.log(e)/Math.LN2)}function Ot(e,t,n,r,i){let a=Math.cos,o=Math.sin,s=a(n/2),c=o(n/2),l=a((t+r)/2),u=o((t+r)/2),d=a((t-r)/2),f=o((t-r)/2),p=a((r-t)/2),m=o((r-t)/2);switch(i){case`XYX`:e.set(s*u,c*d,c*f,s*l);break;case`YZY`:e.set(c*f,s*u,c*d,s*l);break;case`ZXZ`:e.set(c*d,c*f,s*u,s*l);break;case`XZX`:e.set(s*u,c*m,c*p,s*l);break;case`YXY`:e.set(c*p,s*u,c*m,s*l);break;case`ZYZ`:e.set(c*m,c*p,s*u,s*l);break;default:L(`MathUtils: .setQuaternionFromProperEuler() encountered an unknown order: `+i)}}function kt(e){switch(e.constructor){case Uint32Array:return 0xffffffff;case Uint16Array:return 65535;case Uint8Array:case Uint8ClampedArray:return 255;case Int32Array:return 0x7fffffff;case Int16Array:return 32767;case Int8Array:return 127;default:return}}function At(e,t){if(t.constructor===Float32Array)return e;let n=kt(t);if(n===void 0)throw Error(`THREE.MathUtils: Invalid component type.`);return Math.max(e/n,-1)}function jt(e,t){if(t.constructor===Float32Array)return e;let n=kt(t);if(n===void 0)throw Error(`THREE.MathUtils: Invalid component type.`);return Math.round(e*n)}var Mt={DEG2RAD:ct,RAD2DEG:lt,generateUUID:ut,clamp:z,euclideanModulo:dt,mapLinear:ft,inverseLerp:pt,lerp:mt,damp:ht,pingpong:gt,smoothstep:_t,smootherstep:vt,randInt:yt,randFloat:bt,randFloatSpread:xt,seededRandom:St,degToRad:Ct,radToDeg:wt,isPowerOfTwo:Tt,ceilPowerOfTwo:Et,floorPowerOfTwo:Dt,setQuaternionFromProperEuler:Ot,normalize:jt,denormalize:At},B=class{static{this.prototype.isVector2=!0}constructor(e=0,t=0){this.x=e,this.y=t}get width(){return this.x}set width(e){this.x=e}get height(){return this.y}set height(e){this.y=e}set(e,t){return this.x=e,this.y=t,this}setScalar(e){return this.x=e,this.y=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;default:throw Error(`THREE.Vector2: index is out of range: `+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;default:throw Error(`THREE.Vector2: index is out of range: `+e)}}clone(){return new this.constructor(this.x,this.y)}copy(e){return this.x=e.x,this.y=e.y,this}add(e){return this.x+=e.x,this.y+=e.y,this}addScalar(e){return this.x+=e,this.y+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this}subScalar(e){return this.x-=e,this.y-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this}multiply(e){return this.x*=e.x,this.y*=e.y,this}multiplyScalar(e){return this.x*=e,this.y*=e,this}divide(e){return this.x/=e.x,this.y/=e.y,this}divideScalar(e){return this.multiplyScalar(1/e)}applyMatrix3(e){let t=this.x,n=this.y,r=e.elements;return this.x=r[0]*t+r[3]*n+r[6],this.y=r[1]*t+r[4]*n+r[7],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this}clamp(e,t){return this.x=z(this.x,e.x,t.x),this.y=z(this.y,e.y,t.y),this}clampScalar(e,t){return this.x=z(this.x,e,t),this.y=z(this.y,e,t),this}clampLength(e,t){let n=this.length();return this.divideScalar(n||1).multiplyScalar(z(n,e,t))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(e){return this.x*e.x+this.y*e.y}cross(e){return this.x*e.y-this.y*e.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(e){let t=Math.sqrt(this.lengthSq()*e.lengthSq());if(t===0)return Math.PI/2;let n=this.dot(e)/t;return Math.acos(z(n,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){let t=this.x-e.x,n=this.y-e.y;return t*t+n*n}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this}lerpVectors(e,t,n){return this.x=e.x+(t.x-e.x)*n,this.y=e.y+(t.y-e.y)*n,this}equals(e){return e.x===this.x&&e.y===this.y}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this}rotateAround(e,t){let n=Math.cos(t),r=Math.sin(t),i=this.x-e.x,a=this.y-e.y;return this.x=i*n-a*r+e.x,this.y=i*r+a*n+e.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}},Nt=class{constructor(e=0,t=0,n=0,r=1){this.isQuaternion=!0,this._x=e,this._y=t,this._z=n,this._w=r}static slerpFlat(e,t,n,r,i,a,o){let s=n[r+0],c=n[r+1],l=n[r+2],u=n[r+3],d=i[a+0],f=i[a+1],p=i[a+2],m=i[a+3];if(u!==m||s!==d||c!==f||l!==p){let e=s*d+c*f+l*p+u*m;e<0&&(d=-d,f=-f,p=-p,m=-m,e=-e);let t=1-o;if(e<.9995){let n=Math.acos(e),r=Math.sin(n);t=Math.sin(t*n)/r,o=Math.sin(o*n)/r,s=s*t+d*o,c=c*t+f*o,l=l*t+p*o,u=u*t+m*o}else{s=s*t+d*o,c=c*t+f*o,l=l*t+p*o,u=u*t+m*o;let e=1/Math.sqrt(s*s+c*c+l*l+u*u);s*=e,c*=e,l*=e,u*=e}}e[t]=s,e[t+1]=c,e[t+2]=l,e[t+3]=u}static multiplyQuaternionsFlat(e,t,n,r,i,a){let o=n[r],s=n[r+1],c=n[r+2],l=n[r+3],u=i[a],d=i[a+1],f=i[a+2],p=i[a+3];return e[t]=o*p+l*u+s*f-c*d,e[t+1]=s*p+l*d+c*u-o*f,e[t+2]=c*p+l*f+o*d-s*u,e[t+3]=l*p-o*u-s*d-c*f,e}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get w(){return this._w}set w(e){this._w=e,this._onChangeCallback()}set(e,t,n,r){return this._x=e,this._y=t,this._z=n,this._w=r,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(e){return this._x=e.x,this._y=e.y,this._z=e.z,this._w=e.w,this._onChangeCallback(),this}setFromEuler(e,t=!0){let n=e._x,r=e._y,i=e._z,a=e._order,o=Math.cos,s=Math.sin,c=o(n/2),l=o(r/2),u=o(i/2),d=s(n/2),f=s(r/2),p=s(i/2);switch(a){case`XYZ`:this._x=d*l*u+c*f*p,this._y=c*f*u-d*l*p,this._z=c*l*p+d*f*u,this._w=c*l*u-d*f*p;break;case`YXZ`:this._x=d*l*u+c*f*p,this._y=c*f*u-d*l*p,this._z=c*l*p-d*f*u,this._w=c*l*u+d*f*p;break;case`ZXY`:this._x=d*l*u-c*f*p,this._y=c*f*u+d*l*p,this._z=c*l*p+d*f*u,this._w=c*l*u-d*f*p;break;case`ZYX`:this._x=d*l*u-c*f*p,this._y=c*f*u+d*l*p,this._z=c*l*p-d*f*u,this._w=c*l*u+d*f*p;break;case`YZX`:this._x=d*l*u+c*f*p,this._y=c*f*u+d*l*p,this._z=c*l*p-d*f*u,this._w=c*l*u-d*f*p;break;case`XZY`:this._x=d*l*u-c*f*p,this._y=c*f*u-d*l*p,this._z=c*l*p+d*f*u,this._w=c*l*u+d*f*p;break;default:L(`Quaternion: .setFromEuler() encountered an unknown order: `+a)}return t===!0&&this._onChangeCallback(),this}setFromAxisAngle(e,t){let n=t/2,r=Math.sin(n);return this._x=e.x*r,this._y=e.y*r,this._z=e.z*r,this._w=Math.cos(n),this._onChangeCallback(),this}setFromRotationMatrix(e){let t=e.elements,n=t[0],r=t[4],i=t[8],a=t[1],o=t[5],s=t[9],c=t[2],l=t[6],u=t[10],d=n+o+u;if(d>0){let e=.5/Math.sqrt(d+1);this._w=.25/e,this._x=(l-s)*e,this._y=(i-c)*e,this._z=(a-r)*e}else if(n>o&&n>u){let e=2*Math.sqrt(1+n-o-u);this._w=(l-s)/e,this._x=.25*e,this._y=(r+a)/e,this._z=(i+c)/e}else if(o>u){let e=2*Math.sqrt(1+o-n-u);this._w=(i-c)/e,this._x=(r+a)/e,this._y=.25*e,this._z=(s+l)/e}else{let e=2*Math.sqrt(1+u-n-o);this._w=(a-r)/e,this._x=(i+c)/e,this._y=(s+l)/e,this._z=.25*e}return this._onChangeCallback(),this}setFromUnitVectors(e,t){let n=e.dot(t)+1;return n<1e-8?(n=0,Math.abs(e.x)>Math.abs(e.z)?(this._x=-e.y,this._y=e.x,this._z=0,this._w=n):(this._x=0,this._y=-e.z,this._z=e.y,this._w=n)):(this._x=e.y*t.z-e.z*t.y,this._y=e.z*t.x-e.x*t.z,this._z=e.x*t.y-e.y*t.x,this._w=n),this.normalize()}angleTo(e){return 2*Math.acos(Math.abs(z(this.dot(e),-1,1)))}rotateTowards(e,t){let n=this.angleTo(e);if(n===0)return this;let r=Math.min(1,t/n);return this.slerp(e,r),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(e){return this._x*e._x+this._y*e._y+this._z*e._z+this._w*e._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let e=this.length();return e===0?(this._x=0,this._y=0,this._z=0,this._w=1):(e=1/e,this._x*=e,this._y*=e,this._z*=e,this._w*=e),this._onChangeCallback(),this}multiply(e){return this.multiplyQuaternions(this,e)}premultiply(e){return this.multiplyQuaternions(e,this)}multiplyQuaternions(e,t){let n=e._x,r=e._y,i=e._z,a=e._w,o=t._x,s=t._y,c=t._z,l=t._w;return this._x=n*l+a*o+r*c-i*s,this._y=r*l+a*s+i*o-n*c,this._z=i*l+a*c+n*s-r*o,this._w=a*l-n*o-r*s-i*c,this._onChangeCallback(),this}slerp(e,t){let n=e._x,r=e._y,i=e._z,a=e._w,o=this.dot(e);o<0&&(n=-n,r=-r,i=-i,a=-a,o=-o);let s=1-t;if(o<.9995){let e=Math.acos(o),c=Math.sin(e);s=Math.sin(s*e)/c,t=Math.sin(t*e)/c,this._x=this._x*s+n*t,this._y=this._y*s+r*t,this._z=this._z*s+i*t,this._w=this._w*s+a*t,this._onChangeCallback()}else this._x=this._x*s+n*t,this._y=this._y*s+r*t,this._z=this._z*s+i*t,this._w=this._w*s+a*t,this.normalize();return this}slerpQuaternions(e,t,n){return this.copy(e).slerp(t,n)}random(){let e=2*Math.PI*Math.random(),t=2*Math.PI*Math.random(),n=Math.random(),r=Math.sqrt(1-n),i=Math.sqrt(n);return this.set(r*Math.sin(e),r*Math.cos(e),i*Math.sin(t),i*Math.cos(t))}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._w===this._w}fromArray(e,t=0){return this._x=e[t],this._y=e[t+1],this._z=e[t+2],this._w=e[t+3],this._onChangeCallback(),this}toArray(e=[],t=0){return e[t]=this._x,e[t+1]=this._y,e[t+2]=this._z,e[t+3]=this._w,e}fromBufferAttribute(e,t){return this._x=e.getX(t),this._y=e.getY(t),this._z=e.getZ(t),this._w=e.getW(t),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}},V=class{static{this.prototype.isVector3=!0}constructor(e=0,t=0,n=0){this.x=e,this.y=t,this.z=n}set(e,t,n){return n===void 0&&(n=this.z),this.x=e,this.y=t,this.z=n,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;case 2:this.z=t;break;default:throw Error(`THREE.Vector3: index is out of range: `+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw Error(`THREE.Vector3: index is out of range: `+e)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this.z=e.z+t.z,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this.z+=e.z*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this.z=e.z-t.z,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this}multiplyVectors(e,t){return this.x=e.x*t.x,this.y=e.y*t.y,this.z=e.z*t.z,this}applyEuler(e){return this.applyQuaternion(Ft.setFromEuler(e))}applyAxisAngle(e,t){return this.applyQuaternion(Ft.setFromAxisAngle(e,t))}applyMatrix3(e){let t=this.x,n=this.y,r=this.z,i=e.elements;return this.x=i[0]*t+i[3]*n+i[6]*r,this.y=i[1]*t+i[4]*n+i[7]*r,this.z=i[2]*t+i[5]*n+i[8]*r,this}applyNormalMatrix(e){return this.applyMatrix3(e).normalize()}applyMatrix4(e){let t=this.x,n=this.y,r=this.z,i=e.elements,a=1/(i[3]*t+i[7]*n+i[11]*r+i[15]);return this.x=(i[0]*t+i[4]*n+i[8]*r+i[12])*a,this.y=(i[1]*t+i[5]*n+i[9]*r+i[13])*a,this.z=(i[2]*t+i[6]*n+i[10]*r+i[14])*a,this}applyQuaternion(e){let t=this.x,n=this.y,r=this.z,i=e.x,a=e.y,o=e.z,s=e.w,c=2*(a*r-o*n),l=2*(o*t-i*r),u=2*(i*n-a*t);return this.x=t+s*c+a*u-o*l,this.y=n+s*l+o*c-i*u,this.z=r+s*u+i*l-a*c,this}project(e){return this.applyMatrix4(e.matrixWorldInverse).applyMatrix4(e.projectionMatrix)}unproject(e){return this.applyMatrix4(e.projectionMatrixInverse).applyMatrix4(e.matrixWorld)}transformDirection(e){let t=this.x,n=this.y,r=this.z,i=e.elements;return this.x=i[0]*t+i[4]*n+i[8]*r,this.y=i[1]*t+i[5]*n+i[9]*r,this.z=i[2]*t+i[6]*n+i[10]*r,this.normalize()}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this}divideScalar(e){return this.multiplyScalar(1/e)}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this}clamp(e,t){return this.x=z(this.x,e.x,t.x),this.y=z(this.y,e.y,t.y),this.z=z(this.z,e.z,t.z),this}clampScalar(e,t){return this.x=z(this.x,e,t),this.y=z(this.y,e,t),this.z=z(this.z,e,t),this}clampLength(e,t){let n=this.length();return this.divideScalar(n||1).multiplyScalar(z(n,e,t))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this.z+=(e.z-this.z)*t,this}lerpVectors(e,t,n){return this.x=e.x+(t.x-e.x)*n,this.y=e.y+(t.y-e.y)*n,this.z=e.z+(t.z-e.z)*n,this}cross(e){return this.crossVectors(this,e)}crossVectors(e,t){let n=e.x,r=e.y,i=e.z,a=t.x,o=t.y,s=t.z;return this.x=r*s-i*o,this.y=i*a-n*s,this.z=n*o-r*a,this}projectOnVector(e){let t=e.lengthSq();if(t===0)return this.set(0,0,0);let n=e.dot(this)/t;return this.copy(e).multiplyScalar(n)}projectOnPlane(e){return Pt.copy(this).projectOnVector(e),this.sub(Pt)}reflect(e){return this.sub(Pt.copy(e).multiplyScalar(2*this.dot(e)))}angleTo(e){let t=Math.sqrt(this.lengthSq()*e.lengthSq());if(t===0)return Math.PI/2;let n=this.dot(e)/t;return Math.acos(z(n,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){let t=this.x-e.x,n=this.y-e.y,r=this.z-e.z;return t*t+n*n+r*r}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)+Math.abs(this.z-e.z)}setFromSpherical(e){return this.setFromSphericalCoords(e.radius,e.phi,e.theta)}setFromSphericalCoords(e,t,n){let r=Math.sin(t)*e;return this.x=r*Math.sin(n),this.y=Math.cos(t)*e,this.z=r*Math.cos(n),this}setFromCylindrical(e){return this.setFromCylindricalCoords(e.radius,e.theta,e.y)}setFromCylindricalCoords(e,t,n){return this.x=e*Math.sin(t),this.y=n,this.z=e*Math.cos(t),this}setFromMatrixPosition(e){let t=e.elements;return this.x=t[12],this.y=t[13],this.z=t[14],this}setFromMatrixScale(e){let t=this.setFromMatrixColumn(e,0).length(),n=this.setFromMatrixColumn(e,1).length(),r=this.setFromMatrixColumn(e,2).length();return this.x=t,this.y=n,this.z=r,this}setFromMatrixColumn(e,t){return this.fromArray(e.elements,t*4)}setFromMatrix3Column(e,t){return this.fromArray(e.elements,t*3)}setFromEuler(e){return this.x=e._x,this.y=e._y,this.z=e._z,this}setFromColor(e){return this.x=e.r,this.y=e.g,this.z=e.b,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this.z=e[t+2],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e[t+2]=this.z,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this.z=e.getZ(t),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){let e=Math.random()*Math.PI*2,t=Math.random()*2-1,n=Math.sqrt(1-t*t);return this.x=n*Math.cos(e),this.y=t,this.z=n*Math.sin(e),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}},Pt=new V,Ft=new Nt,H=class{static{this.prototype.isMatrix3=!0}constructor(e,t,n,r,i,a,o,s,c){this.elements=[1,0,0,0,1,0,0,0,1],e!==void 0&&this.set(e,t,n,r,i,a,o,s,c)}set(e,t,n,r,i,a,o,s,c){let l=this.elements;return l[0]=e,l[1]=r,l[2]=o,l[3]=t,l[4]=i,l[5]=s,l[6]=n,l[7]=a,l[8]=c,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(e){let t=this.elements,n=e.elements;return t[0]=n[0],t[1]=n[1],t[2]=n[2],t[3]=n[3],t[4]=n[4],t[5]=n[5],t[6]=n[6],t[7]=n[7],t[8]=n[8],this}extractBasis(e,t,n){return e.setFromMatrix3Column(this,0),t.setFromMatrix3Column(this,1),n.setFromMatrix3Column(this,2),this}setFromMatrix4(e){let t=e.elements;return this.set(t[0],t[4],t[8],t[1],t[5],t[9],t[2],t[6],t[10]),this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,t){let n=e.elements,r=t.elements,i=this.elements,a=n[0],o=n[3],s=n[6],c=n[1],l=n[4],u=n[7],d=n[2],f=n[5],p=n[8],m=r[0],h=r[3],g=r[6],_=r[1],v=r[4],y=r[7],b=r[2],x=r[5],S=r[8];return i[0]=a*m+o*_+s*b,i[3]=a*h+o*v+s*x,i[6]=a*g+o*y+s*S,i[1]=c*m+l*_+u*b,i[4]=c*h+l*v+u*x,i[7]=c*g+l*y+u*S,i[2]=d*m+f*_+p*b,i[5]=d*h+f*v+p*x,i[8]=d*g+f*y+p*S,this}multiplyScalar(e){let t=this.elements;return t[0]*=e,t[3]*=e,t[6]*=e,t[1]*=e,t[4]*=e,t[7]*=e,t[2]*=e,t[5]*=e,t[8]*=e,this}determinant(){let e=this.elements,t=e[0],n=e[1],r=e[2],i=e[3],a=e[4],o=e[5],s=e[6],c=e[7],l=e[8];return t*a*l-t*o*c-n*i*l+n*o*s+r*i*c-r*a*s}invert(){let e=this.elements,t=e[0],n=e[1],r=e[2],i=e[3],a=e[4],o=e[5],s=e[6],c=e[7],l=e[8],u=l*a-o*c,d=o*s-l*i,f=c*i-a*s,p=t*u+n*d+r*f;if(p===0)return this.set(0,0,0,0,0,0,0,0,0);let m=1/p;return e[0]=u*m,e[1]=(r*c-l*n)*m,e[2]=(o*n-r*a)*m,e[3]=d*m,e[4]=(l*t-r*s)*m,e[5]=(r*i-o*t)*m,e[6]=f*m,e[7]=(n*s-c*t)*m,e[8]=(a*t-n*i)*m,this}transpose(){let e,t=this.elements;return e=t[1],t[1]=t[3],t[3]=e,e=t[2],t[2]=t[6],t[6]=e,e=t[5],t[5]=t[7],t[7]=e,this}getNormalMatrix(e){return this.setFromMatrix4(e).invert().transpose()}transposeIntoArray(e){let t=this.elements;return e[0]=t[0],e[1]=t[3],e[2]=t[6],e[3]=t[1],e[4]=t[4],e[5]=t[7],e[6]=t[2],e[7]=t[5],e[8]=t[8],this}setUvTransform(e,t,n,r,i,a,o){let s=Math.cos(i),c=Math.sin(i);return this.set(n*s,n*c,-n*(s*a+c*o)+a+e,-r*c,r*s,-r*(-c*a+s*o)+o+t,0,0,1),this}scale(e,t){return nt(`Matrix3: .scale() is deprecated. Use .makeScale() instead.`),this.premultiply(It.makeScale(e,t)),this}rotate(e){return nt(`Matrix3: .rotate() is deprecated. Use .makeRotation() instead.`),this.premultiply(It.makeRotation(-e)),this}translate(e,t){return nt(`Matrix3: .translate() is deprecated. Use .makeTranslation() instead.`),this.premultiply(It.makeTranslation(e,t)),this}makeTranslation(e,t){return e.isVector2?this.set(1,0,e.x,0,1,e.y,0,0,1):this.set(1,0,e,0,1,t,0,0,1),this}makeRotation(e){let t=Math.cos(e),n=Math.sin(e);return this.set(t,-n,0,n,t,0,0,0,1),this}makeScale(e,t){return this.set(e,0,0,0,t,0,0,0,1),this}equals(e){let t=this.elements,n=e.elements;for(let e=0;e<9;e++)if(t[e]!==n[e])return!1;return!0}fromArray(e,t=0){for(let n=0;n<9;n++)this.elements[n]=e[n+t];return this}toArray(e=[],t=0){let n=this.elements;return e[t]=n[0],e[t+1]=n[1],e[t+2]=n[2],e[t+3]=n[3],e[t+4]=n[4],e[t+5]=n[5],e[t+6]=n[6],e[t+7]=n[7],e[t+8]=n[8],e}clone(){return new this.constructor().fromArray(this.elements)}},It=new H,Lt=new H().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),Rt=new H().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);function zt(){let e={enabled:!0,workingColorSpace:He,spaces:{},convert:function(e,t,n){return this.enabled===!1||t===n||!t||!n||(this.spaces[t].transfer===`srgb`&&(e.r=Vt(e.r),e.g=Vt(e.g),e.b=Vt(e.b)),this.spaces[t].primaries!==this.spaces[n].primaries&&(e.applyMatrix3(this.spaces[t].toXYZ),e.applyMatrix3(this.spaces[n].fromXYZ)),this.spaces[n].transfer===`srgb`&&(e.r=Ht(e.r),e.g=Ht(e.g),e.b=Ht(e.b))),e},workingToColorSpace:function(e,t){return this.convert(e,this.workingColorSpace,t)},colorSpaceToWorking:function(e,t){return this.convert(e,t,this.workingColorSpace)},getPrimaries:function(e){return this.spaces[e].primaries},getTransfer:function(e){return e===``?Ue:this.spaces[e].transfer},getToneMappingMode:function(e){return this.spaces[e].outputColorSpaceConfig.toneMappingMode||`standard`},getLuminanceCoefficients:function(e,t=this.workingColorSpace){return e.fromArray(this.spaces[t].luminanceCoefficients)},define:function(e){Object.assign(this.spaces,e)},_getMatrix:function(e,t,n){return e.copy(this.spaces[n].fromXYZ).multiply(this.spaces[t].toXYZ)},_getDrawingBufferColorSpace:function(e){return this.spaces[e].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(e=this.workingColorSpace){return this.spaces[e].workingColorSpaceConfig.unpackColorSpace}},t=[.64,.33,.3,.6,.15,.06],n=[.2126,.7152,.0722],r=[.3127,.329];return e.define({[He]:{primaries:t,whitePoint:r,transfer:Ue,toXYZ:Lt,fromXYZ:Rt,luminanceCoefficients:n,workingColorSpaceConfig:{unpackColorSpace:Ve},outputColorSpaceConfig:{drawingBufferColorSpace:Ve}},[Ve]:{primaries:t,whitePoint:r,transfer:We,toXYZ:Lt,fromXYZ:Rt,luminanceCoefficients:n,outputColorSpaceConfig:{drawingBufferColorSpace:Ve}}}),e}var Bt=zt();function Vt(e){return e<.04045?e*.0773993808:(e*.9478672986+.0521327014)**2.4}function Ht(e){return e<.0031308?e*12.92:1.055*e**.41666-.055}var Ut,Wt=class{static getDataURL(e,t=`image/png`){if(/^data:/i.test(e.src)||typeof HTMLCanvasElement>`u`)return e.src;let n;if(e instanceof HTMLCanvasElement)n=e;else{Ut===void 0&&(Ut=Ze(`canvas`)),Ut.width=e.width,Ut.height=e.height;let t=Ut.getContext(`2d`);e instanceof ImageData?t.putImageData(e,0,0):t.drawImage(e,0,0,e.width,e.height),n=Ut}return n.toDataURL(t)}static sRGBToLinear(e){if(typeof HTMLImageElement<`u`&&e instanceof HTMLImageElement||typeof HTMLCanvasElement<`u`&&e instanceof HTMLCanvasElement||typeof ImageBitmap<`u`&&e instanceof ImageBitmap){let t=Ze(`canvas`);t.width=e.width,t.height=e.height;let n=t.getContext(`2d`);n.drawImage(e,0,0,e.width,e.height);let r=n.getImageData(0,0,e.width,e.height),i=r.data;for(let e=0;e<i.length;e++)i[e]=Vt(i[e]/255)*255;return n.putImageData(r,0,0),t}if(e.data){let t=e.data.slice(0);for(let e=0;e<t.length;e++)t instanceof Uint8Array||t instanceof Uint8ClampedArray?t[e]=Math.floor(Vt(t[e]/255)*255):t[e]=Vt(t[e]);return{data:t,width:e.width,height:e.height}}return L(`ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied.`),e}},Gt=0,Kt=class{constructor(e=null){this.isTextureSource=!0,Object.defineProperty(this,"id",{value:Gt++}),this.uuid=ut(),this.data=e,this.dataReady=!0,this.version=0}getSize(e){let t=this.data;return typeof HTMLVideoElement<`u`&&t instanceof HTMLVideoElement?e.set(t.videoWidth,t.videoHeight,0):typeof VideoFrame<`u`&&t instanceof VideoFrame?e.set(t.displayWidth,t.displayHeight,0):t===null?e.set(0,0,0):e.set(t.width||0,t.height||0,t.depth||0),e}set needsUpdate(e){e===!0&&this.version++}toJSON(e){let t=e===void 0||typeof e==`string`;if(!t&&e.images[this.uuid]!==void 0)return e.images[this.uuid];let n={uuid:this.uuid,url:``},r=this.data;if(r!==null){let e;if(Array.isArray(r)){e=[];for(let t=0,n=r.length;t<n;t++)r[t].isDataTexture?e.push(qt(r[t].image)):e.push(qt(r[t]))}else e=qt(r);n.url=e}return t||(e.images[this.uuid]=n),n}};function qt(e){return typeof HTMLImageElement<`u`&&e instanceof HTMLImageElement||typeof HTMLCanvasElement<`u`&&e instanceof HTMLCanvasElement||typeof ImageBitmap<`u`&&e instanceof ImageBitmap?Wt.getDataURL(e):e.data?{data:Array.from(e.data),width:e.width,height:e.height,type:e.data.constructor.name}:(L(`Texture: Unable to serialize Texture.`),{})}var Jt=0,Yt=new V,Xt=class e extends at{constructor(t=e.DEFAULT_IMAGE,n=e.DEFAULT_MAPPING,i=r,a=r,o=c,s=u,l=E,f=d,p=e.DEFAULT_ANISOTROPY,m=``){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:Jt++}),this.uuid=ut(),this.name=``,this.source=new Kt(t),this.mipmaps=[],this.mapping=n,this.channel=0,this.wrapS=i,this.wrapT=a,this.magFilter=o,this.minFilter=s,this.anisotropy=p,this.format=l,this.internalFormat=null,this.type=f,this.offset=new B(0,0),this.repeat=new B(1,1),this.center=new B(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new H,this.generateMipmaps=!0,this.mipmapsAutoUpdate=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=m,this.userData={},this.updateRanges=[],this.version=0,this.onUpdate=null,this.renderTarget=null,this.isRenderTargetTexture=!1,this.isArrayTexture=!!(t&&t.depth&&t.depth>1),this.pmremVersion=0,this.isPMREMTexture=!1,this.normalized=!1}get width(){return this.source.getSize(Yt).x}get height(){return this.source.getSize(Yt).y}get depth(){return this.source.getSize(Yt).z}get image(){return this.source.data}set image(e){this.source.data=e}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}addUpdateRange(e,t){this.updateRanges.push({start:e,count:t})}clearUpdateRanges(){this.updateRanges.length=0}clone(){return new this.constructor().copy(this)}copy(e){return this.name=e.name,this.source=e.source,this.mipmaps=e.mipmaps.slice(0),this.mapping=e.mapping,this.channel=e.channel,this.wrapS=e.wrapS,this.wrapT=e.wrapT,this.magFilter=e.magFilter,this.minFilter=e.minFilter,this.anisotropy=e.anisotropy,this.format=e.format,this.internalFormat=e.internalFormat,this.type=e.type,this.normalized=e.normalized,this.offset.copy(e.offset),this.repeat.copy(e.repeat),this.center.copy(e.center),this.rotation=e.rotation,this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrix.copy(e.matrix),this.generateMipmaps=e.generateMipmaps,this.mipmapsAutoUpdate=e.mipmapsAutoUpdate,this.premultiplyAlpha=e.premultiplyAlpha,this.flipY=e.flipY,this.unpackAlignment=e.unpackAlignment,this.colorSpace=e.colorSpace,this.renderTarget=e.renderTarget,this.isRenderTargetTexture=e.isRenderTargetTexture,this.isPMREMTexture=e.isPMREMTexture,this.isArrayTexture=e.isArrayTexture,this.userData=JSON.parse(JSON.stringify(e.userData)),this.needsUpdate=!0,this}setValues(e){for(let t in e){let n=e[t];if(n===void 0){L(`Texture.setValues(): parameter '${t}' has value of undefined.`);continue}let r=this[t];r===void 0?L(`Texture.setValues(): property '${t}' does not exist.`):r&&n&&r.isVector2&&n.isVector2||r&&n&&r.isVector3&&n.isVector3||r&&n&&r.isMatrix3&&n.isMatrix3?r.copy(n):this[t]=n}}toJSON(e){let t=e===void 0||typeof e==`string`;if(!t&&e.textures[this.uuid]!==void 0)return e.textures[this.uuid];let n={metadata:{version:4.7,type:`Texture`,generator:`Texture.toJSON`},uuid:this.uuid,name:this.name,image:this.source.toJSON(e).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,normalized:this.normalized,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,mipmapsAutoUpdate:this.mipmapsAutoUpdate,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(n.userData=this.userData),t||(e.textures[this.uuid]=n),n}dispose(){this.dispatchEvent({type:`dispose`})}transformUv(e){if(this.mapping!==300)return e;if(e.applyMatrix3(this.matrix),e.x<0||e.x>1)switch(this.wrapS){case n:e.x-=Math.floor(e.x);break;case r:e.x=e.x<0?0:1;break;case i:Math.abs(Math.floor(e.x)%2)===1?e.x=Math.ceil(e.x)-e.x:e.x-=Math.floor(e.x)}if(e.y<0||e.y>1)switch(this.wrapT){case n:e.y-=Math.floor(e.y);break;case r:e.y=e.y<0?0:1;break;case i:Math.abs(Math.floor(e.y)%2)===1?e.y=Math.ceil(e.y)-e.y:e.y-=Math.floor(e.y)}return this.flipY&&(e.y=1-e.y),e}set needsUpdate(e){e===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(e){e===!0&&this.pmremVersion++}};Xt.DEFAULT_IMAGE=null,Xt.DEFAULT_MAPPING=300,Xt.DEFAULT_ANISOTROPY=1;var Zt=class{static{this.prototype.isVector4=!0}constructor(e=0,t=0,n=0,r=1){this.x=e,this.y=t,this.z=n,this.w=r}get width(){return this.z}set width(e){this.z=e}get height(){return this.w}set height(e){this.w=e}set(e,t,n,r){return this.x=e,this.y=t,this.z=n,this.w=r,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this.w=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setW(e){return this.w=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;case 2:this.z=t;break;case 3:this.w=t;break;default:throw Error(`THREE.Vector4: index is out of range: `+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw Error(`THREE.Vector4: index is out of range: `+e)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this.w=e.w===void 0?1:e.w,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this.w+=e.w,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this.w+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this.z=e.z+t.z,this.w=e.w+t.w,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this.z+=e.z*t,this.w+=e.w*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this.w-=e.w,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this.w-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this.z=e.z-t.z,this.w=e.w-t.w,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this.w*=e.w,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this.w*=e,this}applyMatrix4(e){let t=this.x,n=this.y,r=this.z,i=this.w,a=e.elements;return this.x=a[0]*t+a[4]*n+a[8]*r+a[12]*i,this.y=a[1]*t+a[5]*n+a[9]*r+a[13]*i,this.z=a[2]*t+a[6]*n+a[10]*r+a[14]*i,this.w=a[3]*t+a[7]*n+a[11]*r+a[15]*i,this}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this.w/=e.w,this}divideScalar(e){return this.multiplyScalar(1/e)}setAxisAngleFromQuaternion(e){this.w=2*Math.acos(e.w);let t=Math.sqrt(1-e.w*e.w);return t<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=e.x/t,this.y=e.y/t,this.z=e.z/t),this}setAxisAngleFromRotationMatrix(e){let t,n,r,i,a=.01,o=.1,s=e.elements,c=s[0],l=s[4],u=s[8],d=s[1],f=s[5],p=s[9],m=s[2],h=s[6],g=s[10];if(Math.abs(l-d)<a&&Math.abs(u-m)<a&&Math.abs(p-h)<a){if(Math.abs(l+d)<o&&Math.abs(u+m)<o&&Math.abs(p+h)<o&&Math.abs(c+f+g-3)<o)return this.set(1,0,0,0),this;t=Math.PI;let e=(c+1)/2,s=(f+1)/2,_=(g+1)/2,v=(l+d)/4,y=(u+m)/4,b=(p+h)/4;return e>s&&e>_?e<a?(n=0,r=.707106781,i=.707106781):(n=Math.sqrt(e),r=v/n,i=y/n):s>_?s<a?(n=.707106781,r=0,i=.707106781):(r=Math.sqrt(s),n=v/r,i=b/r):_<a?(n=.707106781,r=.707106781,i=0):(i=Math.sqrt(_),n=y/i,r=b/i),this.set(n,r,i,t),this}let _=Math.sqrt((h-p)*(h-p)+(u-m)*(u-m)+(d-l)*(d-l));return Math.abs(_)<.001&&(_=1),this.x=(h-p)/_,this.y=(u-m)/_,this.z=(d-l)/_,this.w=Math.acos((c+f+g-1)/2),this}setFromMatrixPosition(e){let t=e.elements;return this.x=t[12],this.y=t[13],this.z=t[14],this.w=t[15],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this.w=Math.min(this.w,e.w),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this.w=Math.max(this.w,e.w),this}clamp(e,t){return this.x=z(this.x,e.x,t.x),this.y=z(this.y,e.y,t.y),this.z=z(this.z,e.z,t.z),this.w=z(this.w,e.w,t.w),this}clampScalar(e,t){return this.x=z(this.x,e,t),this.y=z(this.y,e,t),this.z=z(this.z,e,t),this.w=z(this.w,e,t),this}clampLength(e,t){let n=this.length();return this.divideScalar(n||1).multiplyScalar(z(n,e,t))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z+this.w*e.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this.z+=(e.z-this.z)*t,this.w+=(e.w-this.w)*t,this}lerpVectors(e,t,n){return this.x=e.x+(t.x-e.x)*n,this.y=e.y+(t.y-e.y)*n,this.z=e.z+(t.z-e.z)*n,this.w=e.w+(t.w-e.w)*n,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z&&e.w===this.w}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this.z=e[t+2],this.w=e[t+3],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e[t+2]=this.z,e[t+3]=this.w,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this.z=e.getZ(t),this.w=e.getW(t),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}},Qt=class extends at{constructor(e=1,t=1,n={}){super(),n=Object.assign({generateMipmaps:!1,internalFormat:null,minFilter:c,depthBuffer:!0,stencilBuffer:!1,resolveColorBuffer:!0,resolveDepthBuffer:!0,resolveStencilBuffer:!0,storeMultisampledColorBuffer:!0,storeMultisampledDepthBuffer:!0,storeMultisampledStencilBuffer:!0,depthTexture:null,samples:0,count:1,depth:1,multiview:!1,useArrayDepthTexture:!1},n),this.isRenderTarget=!0,this.width=e,this.height=t,this.depth=n.depth,this.scissor=new Zt(0,0,e,t),this.scissorTest=!1,this.viewport=new Zt(0,0,e,t),this.textures=[];let r=n.count;for(let i=0;i<r;i++)this.textures[i]=new Xt({width:e,height:t,depth:n.depth}),this.textures[i].isRenderTargetTexture=!0,this.textures[i].renderTarget=this;this._setTextureOptions(n),this.depthBuffer=n.depthBuffer,this.stencilBuffer=n.stencilBuffer,this.resolveColorBuffer=n.resolveColorBuffer,this.resolveDepthBuffer=n.resolveDepthBuffer,this.resolveStencilBuffer=n.resolveStencilBuffer,this.storeMultisampledColorBuffer=n.storeMultisampledColorBuffer,this.storeMultisampledDepthBuffer=n.storeMultisampledDepthBuffer,this.storeMultisampledStencilBuffer=n.storeMultisampledStencilBuffer,this._depthTexture=null,this.depthTexture=n.depthTexture,this.samples=n.samples,this.multiview=n.multiview,this.useArrayDepthTexture=n.useArrayDepthTexture}_setTextureOptions(e={}){let t={minFilter:c,generateMipmaps:!1,flipY:!1,internalFormat:null};e.mapping!==void 0&&(t.mapping=e.mapping),e.wrapS!==void 0&&(t.wrapS=e.wrapS),e.wrapT!==void 0&&(t.wrapT=e.wrapT),e.wrapR!==void 0&&(t.wrapR=e.wrapR),e.magFilter!==void 0&&(t.magFilter=e.magFilter),e.minFilter!==void 0&&(t.minFilter=e.minFilter),e.format!==void 0&&(t.format=e.format),e.type!==void 0&&(t.type=e.type),e.anisotropy!==void 0&&(t.anisotropy=e.anisotropy),e.colorSpace!==void 0&&(t.colorSpace=e.colorSpace),e.flipY!==void 0&&(t.flipY=e.flipY),e.generateMipmaps!==void 0&&(t.generateMipmaps=e.generateMipmaps),e.mipmapsAutoUpdate!==void 0&&(t.mipmapsAutoUpdate=e.mipmapsAutoUpdate),e.internalFormat!==void 0&&(t.internalFormat=e.internalFormat);for(let e=0;e<this.textures.length;e++)this.textures[e].setValues(t)}get texture(){return this.textures[0]}set texture(e){this.textures[0]=e}set depthTexture(e){this._depthTexture!==null&&this._depthTexture.renderTarget===this&&(this._depthTexture.renderTarget=null),e!==null&&e.renderTarget===null&&(e.renderTarget=this),this._depthTexture=e}get depthTexture(){return this._depthTexture}setSize(e,t,n=1){if(this.width!==e||this.height!==t||this.depth!==n){this.width=e,this.height=t,this.depth=n;for(let r=0,i=this.textures.length;r<i;r++)this.textures[r].image.width=e,this.textures[r].image.height=t,this.textures[r].image.depth=n,this.textures[r].isData3DTexture!==!0&&(this.textures[r].isArrayTexture=this.textures[r].image.depth>1);this.dispose()}this.viewport.set(0,0,e,t),this.scissor.set(0,0,e,t)}clone(){return new this.constructor().copy(this)}copy(e){this.width=e.width,this.height=e.height,this.depth=e.depth,this.scissor.copy(e.scissor),this.scissorTest=e.scissorTest,this.viewport.copy(e.viewport),this.textures.length=0;for(let t=0,n=e.textures.length;t<n;t++){this.textures[t]=e.textures[t].clone(),this.textures[t].isRenderTargetTexture=!0,this.textures[t].renderTarget=this;let n=Object.assign({},e.textures[t].image);this.textures[t].source=new Kt(n)}if(this.depthBuffer=e.depthBuffer,this.stencilBuffer=e.stencilBuffer,this.resolveColorBuffer=e.resolveColorBuffer,this.resolveDepthBuffer=e.resolveDepthBuffer,this.resolveStencilBuffer=e.resolveStencilBuffer,this.storeMultisampledColorBuffer=e.storeMultisampledColorBuffer,this.storeMultisampledDepthBuffer=e.storeMultisampledDepthBuffer,this.storeMultisampledStencilBuffer=e.storeMultisampledStencilBuffer,e.depthTexture!==null){if(e.depthTexture.renderTarget===e){let t=e.depthTexture.clone();t.renderTarget=null,this.depthTexture=t}else this.depthTexture=e.depthTexture}else this.depthTexture=null;return this.samples=e.samples,this.multiview=e.multiview,this.useArrayDepthTexture=e.useArrayDepthTexture,this}dispose(){this.dispatchEvent({type:`dispose`})}},$t=class extends Qt{constructor(e=1,t=1,n={}){super(e,t,n),this.isWebGLRenderTarget=!0}},en=class extends Xt{constructor(e=null,t=1,n=1,i=1){super(null),this.isDataArrayTexture=!0,this.image={data:e,width:t,height:n,depth:i},this.magFilter=a,this.minFilter=a,this.wrapR=r,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1,this.layerUpdates=new Set}copy(e){return super.copy(e),this.wrapR=e.wrapR,this}addLayerUpdate(e){this.layerUpdates.add(e)}clearLayerUpdates(){this.layerUpdates.clear()}},tn=class extends Xt{constructor(e=null,t=1,n=1,i=1){super(null),this.isData3DTexture=!0,this.image={data:e,width:t,height:n,depth:i},this.magFilter=a,this.minFilter=a,this.wrapR=r,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}copy(e){return super.copy(e),this.wrapR=e.wrapR,this}},nn=class e{static{this.prototype.isMatrix4=!0}constructor(e,t,n,r,i,a,o,s,c,l,u,d,f,p,m,h){this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],e!==void 0&&this.set(e,t,n,r,i,a,o,s,c,l,u,d,f,p,m,h)}set(e,t,n,r,i,a,o,s,c,l,u,d,f,p,m,h){let g=this.elements;return g[0]=e,g[4]=t,g[8]=n,g[12]=r,g[1]=i,g[5]=a,g[9]=o,g[13]=s,g[2]=c,g[6]=l,g[10]=u,g[14]=d,g[3]=f,g[7]=p,g[11]=m,g[15]=h,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new e().fromArray(this.elements)}copy(e){let t=this.elements,n=e.elements;return t[0]=n[0],t[1]=n[1],t[2]=n[2],t[3]=n[3],t[4]=n[4],t[5]=n[5],t[6]=n[6],t[7]=n[7],t[8]=n[8],t[9]=n[9],t[10]=n[10],t[11]=n[11],t[12]=n[12],t[13]=n[13],t[14]=n[14],t[15]=n[15],this}copyPosition(e){let t=this.elements,n=e.elements;return t[12]=n[12],t[13]=n[13],t[14]=n[14],this}setFromMatrix3(e){let t=e.elements;return this.set(t[0],t[3],t[6],0,t[1],t[4],t[7],0,t[2],t[5],t[8],0,0,0,0,1),this}extractBasis(e,t,n){return this.determinantAffine()===0?(e.set(1,0,0),t.set(0,1,0),n.set(0,0,1),this):(e.setFromMatrixColumn(this,0),t.setFromMatrixColumn(this,1),n.setFromMatrixColumn(this,2),this)}makeBasis(e,t,n){return this.set(e.x,t.x,n.x,0,e.y,t.y,n.y,0,e.z,t.z,n.z,0,0,0,0,1),this}extractRotation(e){if(e.determinantAffine()===0)return this.identity();let t=this.elements,n=e.elements,r=1/rn.setFromMatrixColumn(e,0).length(),i=1/rn.setFromMatrixColumn(e,1).length(),a=1/rn.setFromMatrixColumn(e,2).length();return t[0]=n[0]*r,t[1]=n[1]*r,t[2]=n[2]*r,t[3]=0,t[4]=n[4]*i,t[5]=n[5]*i,t[6]=n[6]*i,t[7]=0,t[8]=n[8]*a,t[9]=n[9]*a,t[10]=n[10]*a,t[11]=0,t[12]=0,t[13]=0,t[14]=0,t[15]=1,this}makeRotationFromEuler(e){let t=this.elements,n=e.x,r=e.y,i=e.z,a=Math.cos(n),o=Math.sin(n),s=Math.cos(r),c=Math.sin(r),l=Math.cos(i),u=Math.sin(i);if(e.order===`XYZ`){let e=a*l,n=a*u,r=o*l,i=o*u;t[0]=s*l,t[4]=-s*u,t[8]=c,t[1]=n+r*c,t[5]=e-i*c,t[9]=-o*s,t[2]=i-e*c,t[6]=r+n*c,t[10]=a*s}else if(e.order===`YXZ`){let e=s*l,n=s*u,r=c*l,i=c*u;t[0]=e+i*o,t[4]=r*o-n,t[8]=a*c,t[1]=a*u,t[5]=a*l,t[9]=-o,t[2]=n*o-r,t[6]=i+e*o,t[10]=a*s}else if(e.order===`ZXY`){let e=s*l,n=s*u,r=c*l,i=c*u;t[0]=e-i*o,t[4]=-a*u,t[8]=r+n*o,t[1]=n+r*o,t[5]=a*l,t[9]=i-e*o,t[2]=-a*c,t[6]=o,t[10]=a*s}else if(e.order===`ZYX`){let e=a*l,n=a*u,r=o*l,i=o*u;t[0]=s*l,t[4]=r*c-n,t[8]=e*c+i,t[1]=s*u,t[5]=i*c+e,t[9]=n*c-r,t[2]=-c,t[6]=o*s,t[10]=a*s}else if(e.order===`YZX`){let e=a*s,n=a*c,r=o*s,i=o*c;t[0]=s*l,t[4]=i-e*u,t[8]=r*u+n,t[1]=u,t[5]=a*l,t[9]=-o*l,t[2]=-c*l,t[6]=n*u+r,t[10]=e-i*u}else if(e.order===`XZY`){let e=a*s,n=a*c,r=o*s,i=o*c;t[0]=s*l,t[4]=-u,t[8]=c*l,t[1]=e*u+i,t[5]=a*l,t[9]=n*u-r,t[2]=r*u-n,t[6]=o*l,t[10]=i*u+e}return t[3]=0,t[7]=0,t[11]=0,t[12]=0,t[13]=0,t[14]=0,t[15]=1,this}makeRotationFromQuaternion(e){return this.compose(on,e,sn)}lookAt(e,t,n){let r=this.elements;return un.subVectors(e,t),un.lengthSq()===0&&(un.z=1),un.normalize(),cn.crossVectors(n,un),cn.lengthSq()===0&&(Math.abs(n.z)===1?un.x+=1e-4:un.z+=1e-4,un.normalize(),cn.crossVectors(n,un)),cn.normalize(),ln.crossVectors(un,cn),r[0]=cn.x,r[4]=ln.x,r[8]=un.x,r[1]=cn.y,r[5]=ln.y,r[9]=un.y,r[2]=cn.z,r[6]=ln.z,r[10]=un.z,this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,t){let n=e.elements,r=t.elements,i=this.elements,a=n[0],o=n[4],s=n[8],c=n[12],l=n[1],u=n[5],d=n[9],f=n[13],p=n[2],m=n[6],h=n[10],g=n[14],_=n[3],v=n[7],y=n[11],b=n[15],x=r[0],S=r[4],C=r[8],w=r[12],T=r[1],E=r[5],D=r[9],O=r[13],k=r[2],A=r[6],ee=r[10],te=r[14],ne=r[3],j=r[7],re=r[11],M=r[15];return i[0]=a*x+o*T+s*k+c*ne,i[4]=a*S+o*E+s*A+c*j,i[8]=a*C+o*D+s*ee+c*re,i[12]=a*w+o*O+s*te+c*M,i[1]=l*x+u*T+d*k+f*ne,i[5]=l*S+u*E+d*A+f*j,i[9]=l*C+u*D+d*ee+f*re,i[13]=l*w+u*O+d*te+f*M,i[2]=p*x+m*T+h*k+g*ne,i[6]=p*S+m*E+h*A+g*j,i[10]=p*C+m*D+h*ee+g*re,i[14]=p*w+m*O+h*te+g*M,i[3]=_*x+v*T+y*k+b*ne,i[7]=_*S+v*E+y*A+b*j,i[11]=_*C+v*D+y*ee+b*re,i[15]=_*w+v*O+y*te+b*M,this}multiplyScalar(e){let t=this.elements;return t[0]*=e,t[4]*=e,t[8]*=e,t[12]*=e,t[1]*=e,t[5]*=e,t[9]*=e,t[13]*=e,t[2]*=e,t[6]*=e,t[10]*=e,t[14]*=e,t[3]*=e,t[7]*=e,t[11]*=e,t[15]*=e,this}determinant(){let e=this.elements,t=e[0],n=e[4],r=e[8],i=e[12],a=e[1],o=e[5],s=e[9],c=e[13],l=e[2],u=e[6],d=e[10],f=e[14],p=e[3],m=e[7],h=e[11],g=e[15],_=s*f-c*d,v=o*f-c*u,y=o*d-s*u,b=a*f-c*l,x=a*d-s*l,S=a*u-o*l;return t*(m*_-h*v+g*y)-n*(p*_-h*b+g*x)+r*(p*v-m*b+g*S)-i*(p*y-m*x+h*S)}determinantAffine(){let e=this.elements,t=e[0],n=e[4],r=e[8],i=e[1],a=e[5],o=e[9],s=e[2],c=e[6],l=e[10];return t*(a*l-o*c)-n*(i*l-o*s)+r*(i*c-a*s)}transpose(){let e=this.elements,t;return t=e[1],e[1]=e[4],e[4]=t,t=e[2],e[2]=e[8],e[8]=t,t=e[6],e[6]=e[9],e[9]=t,t=e[3],e[3]=e[12],e[12]=t,t=e[7],e[7]=e[13],e[13]=t,t=e[11],e[11]=e[14],e[14]=t,this}setPosition(e,t,n){let r=this.elements;return e.isVector3?(r[12]=e.x,r[13]=e.y,r[14]=e.z):(r[12]=e,r[13]=t,r[14]=n),this}invert(){let e=this.elements,t=e[0],n=e[1],r=e[2],i=e[3],a=e[4],o=e[5],s=e[6],c=e[7],l=e[8],u=e[9],d=e[10],f=e[11],p=e[12],m=e[13],h=e[14],g=e[15],_=t*o-n*a,v=t*s-r*a,y=t*c-i*a,b=n*s-r*o,x=n*c-i*o,S=r*c-i*s,C=l*m-u*p,w=l*h-d*p,T=l*g-f*p,E=u*h-d*m,D=u*g-f*m,O=d*g-f*h,k=_*O-v*D+y*E+b*T-x*w+S*C;if(k===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);let A=1/k;return e[0]=(o*O-s*D+c*E)*A,e[1]=(r*D-n*O-i*E)*A,e[2]=(m*S-h*x+g*b)*A,e[3]=(d*x-u*S-f*b)*A,e[4]=(s*T-a*O-c*w)*A,e[5]=(t*O-r*T+i*w)*A,e[6]=(h*y-p*S-g*v)*A,e[7]=(l*S-d*y+f*v)*A,e[8]=(a*D-o*T+c*C)*A,e[9]=(n*T-t*D-i*C)*A,e[10]=(p*x-m*y+g*_)*A,e[11]=(u*y-l*x-f*_)*A,e[12]=(o*w-a*E-s*C)*A,e[13]=(t*E-n*w+r*C)*A,e[14]=(m*v-p*b-h*_)*A,e[15]=(l*b-u*v+d*_)*A,this}scale(e){let t=this.elements,n=e.x,r=e.y,i=e.z;return t[0]*=n,t[4]*=r,t[8]*=i,t[1]*=n,t[5]*=r,t[9]*=i,t[2]*=n,t[6]*=r,t[10]*=i,t[3]*=n,t[7]*=r,t[11]*=i,this}getMaxScaleOnAxis(){let e=this.elements,t=e[0]*e[0]+e[1]*e[1]+e[2]*e[2],n=e[4]*e[4]+e[5]*e[5]+e[6]*e[6],r=e[8]*e[8]+e[9]*e[9]+e[10]*e[10];return Math.sqrt(Math.max(t,n,r))}makeTranslation(e,t,n){return e.isVector3?this.set(1,0,0,e.x,0,1,0,e.y,0,0,1,e.z,0,0,0,1):this.set(1,0,0,e,0,1,0,t,0,0,1,n,0,0,0,1),this}makeRotationX(e){let t=Math.cos(e),n=Math.sin(e);return this.set(1,0,0,0,0,t,-n,0,0,n,t,0,0,0,0,1),this}makeRotationY(e){let t=Math.cos(e),n=Math.sin(e);return this.set(t,0,n,0,0,1,0,0,-n,0,t,0,0,0,0,1),this}makeRotationZ(e){let t=Math.cos(e),n=Math.sin(e);return this.set(t,-n,0,0,n,t,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(e,t){let n=Math.cos(t),r=Math.sin(t),i=1-n,a=e.x,o=e.y,s=e.z,c=i*a,l=i*o;return this.set(c*a+n,c*o-r*s,c*s+r*o,0,c*o+r*s,l*o+n,l*s-r*a,0,c*s-r*o,l*s+r*a,i*s*s+n,0,0,0,0,1),this}makeScale(e,t,n){return this.set(e,0,0,0,0,t,0,0,0,0,n,0,0,0,0,1),this}makeShear(e,t,n,r,i,a){return this.set(1,n,i,0,e,1,a,0,t,r,1,0,0,0,0,1),this}compose(e,t,n){let r=this.elements,i=t._x,a=t._y,o=t._z,s=t._w,c=i+i,l=a+a,u=o+o,d=i*c,f=i*l,p=i*u,m=a*l,h=a*u,g=o*u,_=s*c,v=s*l,y=s*u,b=n.x,x=n.y,S=n.z;return r[0]=(1-(m+g))*b,r[1]=(f+y)*b,r[2]=(p-v)*b,r[3]=0,r[4]=(f-y)*x,r[5]=(1-(d+g))*x,r[6]=(h+_)*x,r[7]=0,r[8]=(p+v)*S,r[9]=(h-_)*S,r[10]=(1-(d+m))*S,r[11]=0,r[12]=e.x,r[13]=e.y,r[14]=e.z,r[15]=1,this}decompose(e,t,n){let r=this.elements;e.x=r[12],e.y=r[13],e.z=r[14];let i=this.determinantAffine();if(i===0)return n.set(1,1,1),t.identity(),this;let a=rn.set(r[0],r[1],r[2]).length(),o=rn.set(r[4],r[5],r[6]).length(),s=rn.set(r[8],r[9],r[10]).length();i<0&&(a=-a),an.copy(this);let c=1/a,l=1/o,u=1/s;return an.elements[0]*=c,an.elements[1]*=c,an.elements[2]*=c,an.elements[4]*=l,an.elements[5]*=l,an.elements[6]*=l,an.elements[8]*=u,an.elements[9]*=u,an.elements[10]*=u,t.setFromRotationMatrix(an),n.x=a,n.y=o,n.z=s,this}makePerspective(e,t,n,r,i,a,o=Je,s=!1){let c=this.elements,l=2*i/(t-e),u=2*i/(n-r),d=(t+e)/(t-e),f=(n+r)/(n-r),p,m;if(s)p=i/(a-i),m=a*i/(a-i);else if(o===2e3)p=-(a+i)/(a-i),m=-2*a*i/(a-i);else if(o===2001)p=-a/(a-i),m=-a*i/(a-i);else throw Error(`THREE.Matrix4.makePerspective(): Invalid coordinate system: `+o);return c[0]=l,c[4]=0,c[8]=d,c[12]=0,c[1]=0,c[5]=u,c[9]=f,c[13]=0,c[2]=0,c[6]=0,c[10]=p,c[14]=m,c[3]=0,c[7]=0,c[11]=-1,c[15]=0,this}makeOrthographic(e,t,n,r,i,a,o=Je,s=!1){let c=this.elements,l=2/(t-e),u=2/(n-r),d=-(t+e)/(t-e),f=-(n+r)/(n-r),p,m;if(s)p=1/(a-i),m=a/(a-i);else if(o===2e3)p=-2/(a-i),m=-(a+i)/(a-i);else if(o===2001)p=-1/(a-i),m=-i/(a-i);else throw Error(`THREE.Matrix4.makeOrthographic(): Invalid coordinate system: `+o);return c[0]=l,c[4]=0,c[8]=0,c[12]=d,c[1]=0,c[5]=u,c[9]=0,c[13]=f,c[2]=0,c[6]=0,c[10]=p,c[14]=m,c[3]=0,c[7]=0,c[11]=0,c[15]=1,this}equals(e){let t=this.elements,n=e.elements;for(let e=0;e<16;e++)if(t[e]!==n[e])return!1;return!0}fromArray(e,t=0){for(let n=0;n<16;n++)this.elements[n]=e[n+t];return this}toArray(e=[],t=0){let n=this.elements;return e[t]=n[0],e[t+1]=n[1],e[t+2]=n[2],e[t+3]=n[3],e[t+4]=n[4],e[t+5]=n[5],e[t+6]=n[6],e[t+7]=n[7],e[t+8]=n[8],e[t+9]=n[9],e[t+10]=n[10],e[t+11]=n[11],e[t+12]=n[12],e[t+13]=n[13],e[t+14]=n[14],e[t+15]=n[15],e}},rn=new V,an=new nn,on=new V(0,0,0),sn=new V(1,1,1),cn=new V,ln=new V,un=new V,dn=new nn,fn=new Nt,pn=class e{constructor(t=0,n=0,r=0,i=e.DEFAULT_ORDER){this.isEuler=!0,this._x=t,this._y=n,this._z=r,this._order=i}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get order(){return this._order}set order(e){this._order=e,this._onChangeCallback()}set(e,t,n,r=this._order){return this._x=e,this._y=t,this._z=n,this._order=r,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(e){return this._x=e._x,this._y=e._y,this._z=e._z,this._order=e._order,this._onChangeCallback(),this}setFromRotationMatrix(e,t=this._order,n=!0){let r=e.elements,i=r[0],a=r[4],o=r[8],s=r[1],c=r[5],l=r[9],u=r[2],d=r[6],f=r[10];switch(t){case`XYZ`:this._y=Math.asin(z(o,-1,1)),Math.abs(o)<.9999999?(this._x=Math.atan2(-l,f),this._z=Math.atan2(-a,i)):(this._x=Math.atan2(d,c),this._z=0);break;case`YXZ`:this._x=Math.asin(-z(l,-1,1)),Math.abs(l)<.9999999?(this._y=Math.atan2(o,f),this._z=Math.atan2(s,c)):(this._y=Math.atan2(-u,i),this._z=0);break;case`ZXY`:this._x=Math.asin(z(d,-1,1)),Math.abs(d)<.9999999?(this._y=Math.atan2(-u,f),this._z=Math.atan2(-a,c)):(this._y=0,this._z=Math.atan2(s,i));break;case`ZYX`:this._y=Math.asin(-z(u,-1,1)),Math.abs(u)<.9999999?(this._x=Math.atan2(d,f),this._z=Math.atan2(s,i)):(this._x=0,this._z=Math.atan2(-a,c));break;case`YZX`:this._z=Math.asin(z(s,-1,1)),Math.abs(s)<.9999999?(this._x=Math.atan2(-l,c),this._y=Math.atan2(-u,i)):(this._x=0,this._y=Math.atan2(o,f));break;case`XZY`:this._z=Math.asin(-z(a,-1,1)),Math.abs(a)<.9999999?(this._x=Math.atan2(d,c),this._y=Math.atan2(o,i)):(this._x=Math.atan2(-l,f),this._y=0);break;default:L(`Euler: .setFromRotationMatrix() encountered an unknown order: `+t)}return this._order=t,n===!0&&this._onChangeCallback(),this}setFromQuaternion(e,t,n){return dn.makeRotationFromQuaternion(e),this.setFromRotationMatrix(dn,t,n)}setFromVector3(e,t=this._order){return this.set(e.x,e.y,e.z,t)}reorder(e){return fn.setFromEuler(this),this.setFromQuaternion(fn,e)}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._order===this._order}fromArray(e){return this._x=e[0],this._y=e[1],this._z=e[2],e[3]!==void 0&&(this._order=e[3]),this._onChangeCallback(),this}toArray(e=[],t=0){return e[t]=this._x,e[t+1]=this._y,e[t+2]=this._z,e[t+3]=this._order,e}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}};pn.DEFAULT_ORDER=`XYZ`;var mn=class{constructor(){this.mask=1}set(e){this.mask=1<<e>>>0}enable(e){this.mask|=1<<e}enableAll(){this.mask=-1}toggle(e){this.mask^=1<<e}disable(e){this.mask&=~(1<<e)}disableAll(){this.mask=0}test(e){return(this.mask&e.mask)!==0}isEnabled(e){return!!(this.mask&1<<e)}},hn=0,gn=new V,_n=new Nt,vn=new nn,yn=new V,bn=new V,xn=new V,Sn=new Nt,Cn=new V(1,0,0),wn=new V(0,1,0),Tn=new V(0,0,1),En={type:`added`},Dn={type:`removed`},On={type:`childadded`,child:null},kn={type:`childremoved`,child:null},An=class e extends at{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:hn++}),this.uuid=ut(),this.name=``,this.type=`Object3D`,this.parent=null,this.children=[],this.up=e.DEFAULT_UP.clone();let t=new V,n=new pn,r=new Nt,i=new V(1,1,1);function a(){r.setFromEuler(n,!1)}function o(){n.setFromQuaternion(r,void 0,!1)}n._onChange(a),r._onChange(o),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:t},rotation:{configurable:!0,enumerable:!0,value:n},quaternion:{configurable:!0,enumerable:!0,value:r},scale:{configurable:!0,enumerable:!0,value:i},modelViewMatrix:{value:new nn},normalMatrix:{value:new H}}),this.matrix=new nn,this.matrixWorld=new nn,this.matrixAutoUpdate=e.DEFAULT_MATRIX_AUTO_UPDATE,this.matrixWorldAutoUpdate=e.DEFAULT_MATRIX_WORLD_AUTO_UPDATE,this.matrixWorldNeedsUpdate=!1,this.layers=new mn,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.customDepthMaterial=void 0,this.customDistanceMaterial=void 0,this.static=!1,this.userData={},this.pivot=null}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(e){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(e),this.matrix.decompose(this.position,this.quaternion,this.scale),this.pivot!==null&&this.position.copy(this.pivot).applyMatrix4(this.matrix).sub(this.pivot)}applyQuaternion(e){return this.quaternion.premultiply(e),this}setRotationFromAxisAngle(e,t){this.quaternion.setFromAxisAngle(e,t)}setRotationFromEuler(e){this.quaternion.setFromEuler(e,!0)}setRotationFromMatrix(e){this.quaternion.setFromRotationMatrix(e)}setRotationFromQuaternion(e){this.quaternion.copy(e)}rotateOnAxis(e,t){return _n.setFromAxisAngle(e,t),this.quaternion.multiply(_n),this}rotateOnWorldAxis(e,t){return _n.setFromAxisAngle(e,t),this.quaternion.premultiply(_n),this}rotateX(e){return this.rotateOnAxis(Cn,e)}rotateY(e){return this.rotateOnAxis(wn,e)}rotateZ(e){return this.rotateOnAxis(Tn,e)}translateOnAxis(e,t){return gn.copy(e).applyQuaternion(this.quaternion),this.position.add(gn.multiplyScalar(t)),this}translateX(e){return this.translateOnAxis(Cn,e)}translateY(e){return this.translateOnAxis(wn,e)}translateZ(e){return this.translateOnAxis(Tn,e)}localToWorld(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(this.matrixWorld)}worldToLocal(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(vn.copy(this.matrixWorld).invert())}lookAt(e,t,n){e.isVector3?yn.copy(e):yn.set(e,t,n);let r=this.parent;this.updateWorldMatrix(!0,!1),bn.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?vn.lookAt(bn,yn,this.up):vn.lookAt(yn,bn,this.up),this.quaternion.setFromRotationMatrix(vn),r&&(vn.extractRotation(r.matrixWorld),_n.setFromRotationMatrix(vn),this.quaternion.premultiply(_n.invert()))}add(e){if(arguments.length>1){for(let e=0;e<arguments.length;e++)this.add(arguments[e]);return this}return e===this?(R(`Object3D.add: object can't be added as a child of itself.`,e),this):(e&&e.isObject3D?(e.removeFromParent(),e.parent=this,this.children.push(e),e.dispatchEvent(En),On.child=e,this.dispatchEvent(On),On.child=null):R(`Object3D.add: object not an instance of THREE.Object3D.`,e),this)}remove(e){if(arguments.length>1){for(let e=0;e<arguments.length;e++)this.remove(arguments[e]);return this}let t=this.children.indexOf(e);return t!==-1&&(e.parent=null,this.children.splice(t,1),e.dispatchEvent(Dn),kn.child=e,this.dispatchEvent(kn),kn.child=null),this}removeFromParent(){let e=this.parent;return e!==null&&e.remove(this),this}clear(){return this.remove(...this.children)}attach(e){return this.updateWorldMatrix(!0,!1),vn.copy(this.matrixWorld).invert(),e.parent!==null&&(e.parent.updateWorldMatrix(!0,!1),vn.multiply(e.parent.matrixWorld)),e.applyMatrix4(vn),e.removeFromParent(),e.parent=this,this.children.push(e),e.updateWorldMatrix(!1,!0),e.dispatchEvent(En),On.child=e,this.dispatchEvent(On),On.child=null,this}getObjectById(e){return this.getObjectByProperty(`id`,e)}getObjectByName(e){return this.getObjectByProperty(`name`,e)}getObjectByProperty(e,t){if(this[e]===t)return this;for(let n=0,r=this.children.length;n<r;n++){let r=this.children[n].getObjectByProperty(e,t);if(r!==void 0)return r}}getObjectsByProperty(e,t,n=[]){this[e]===t&&n.push(this);let r=this.children;for(let i=0,a=r.length;i<a;i++)r[i].getObjectsByProperty(e,t,n);return n}getWorldPosition(e){return this.updateWorldMatrix(!0,!1),e.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(bn,e,xn),e}getWorldScale(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(bn,Sn,e),e}getWorldDirection(e){this.updateWorldMatrix(!0,!1);let t=this.matrixWorld.elements;return e.set(t[8],t[9],t[10]).normalize()}raycast(){}intersectsFrustum(){return!0}traverse(e){e(this);let t=this.children;for(let n=0,r=t.length;n<r;n++)t[n].traverse(e)}traverseVisible(e){if(this.visible===!1)return;e(this);let t=this.children;for(let n=0,r=t.length;n<r;n++)t[n].traverseVisible(e)}traverseAncestors(e){let t=this.parent;t!==null&&(e(t),t.traverseAncestors(e))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale);let e=this.pivot;if(e!==null){let t=e.x,n=e.y,r=e.z,i=this.matrix.elements;i[12]+=t-i[0]*t-i[4]*n-i[8]*r,i[13]+=n-i[1]*t-i[5]*n-i[9]*r,i[14]+=r-i[2]*t-i[6]*n-i[10]*r}this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(e){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||e)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,e=!0);let t=this.children;for(let n=0,r=t.length;n<r;n++)t[n].updateMatrixWorld(e)}updateWorldMatrix(e,t,n=!1){let r=this.parent;if(e===!0&&r!==null&&r.updateWorldMatrix(!0,!1),this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||n)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,n=!0),t===!0){let e=this.children;for(let t=0,r=e.length;t<r;t++)e[t].updateWorldMatrix(!1,!0,n)}}toJSON(e){let t=e===void 0||typeof e==`string`,n={};t&&(e={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},n.metadata={version:4.7,type:`Object`,generator:`Object3D.toJSON`});let r={};r.uuid=this.uuid,r.type=this.type,r.name=this.name,r.castShadow=this.castShadow,r.receiveShadow=this.receiveShadow,r.visible=this.visible,r.frustumCulled=this.frustumCulled,r.renderOrder=this.renderOrder,r.static=this.static,r.matrixAutoUpdate=this.matrixAutoUpdate,Object.keys(this.userData).length>0&&(r.userData=this.userData),r.layers=this.layers.mask,r.matrix=this.matrix.toArray(),r.up=this.up.toArray(),this.pivot!==null&&(r.pivot=this.pivot.toArray()),this.morphTargetDictionary!==void 0&&(r.morphTargetDictionary=Object.assign({},this.morphTargetDictionary)),this.morphTargetInfluences!==void 0&&(r.morphTargetInfluences=this.morphTargetInfluences.slice()),this.isInstancedMesh&&(r.type=`InstancedMesh`,r.count=this.count,r.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(r.instanceColor=this.instanceColor.toJSON())),this.isBatchedMesh&&(r.type=`BatchedMesh`,r.perObjectFrustumCulled=this.perObjectFrustumCulled,r.sortObjects=this.sortObjects,r.drawRanges=this._drawRanges,r.reservedRanges=this._reservedRanges,r.geometryInfo=this._geometryInfo.map(e=>({...e,boundingBox:e.boundingBox?e.boundingBox.toJSON():void 0,boundingSphere:e.boundingSphere?e.boundingSphere.toJSON():void 0})),r.instanceInfo=this._instanceInfo.map(e=>({...e})),r.availableInstanceIds=this._availableInstanceIds.slice(),r.availableGeometryIds=this._availableGeometryIds.slice(),r.nextIndexStart=this._nextIndexStart,r.nextVertexStart=this._nextVertexStart,r.geometryCount=this._geometryCount,r.maxInstanceCount=this._maxInstanceCount,r.maxVertexCount=this._maxVertexCount,r.maxIndexCount=this._maxIndexCount,r.geometryInitialized=this._geometryInitialized,r.matricesTexture=this._matricesTexture.toJSON(e),r.indirectTexture=this._indirectTexture.toJSON(e),this._colorsTexture!==null&&(r.colorsTexture=this._colorsTexture.toJSON(e)),this.boundingSphere!==null&&(r.boundingSphere=this.boundingSphere.toJSON()),this.boundingBox!==null&&(r.boundingBox=this.boundingBox.toJSON()));function i(t,n){return t[n.uuid]===void 0&&(t[n.uuid]=n.toJSON(e)),n.uuid}if(this.isScene)this.background&&(this.background.isColor?r.background=this.background.toJSON():this.background.isTexture&&(r.background=this.background.toJSON(e).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(r.environment=this.environment.toJSON(e).uuid);else if(this.isMesh||this.isLine||this.isPoints){r.geometry=i(e.geometries,this.geometry);let t=this.geometry.parameters;if(t!==void 0&&t.shapes!==void 0){let n=t.shapes;if(Array.isArray(n))for(let t=0,r=n.length;t<r;t++){let r=n[t];i(e.shapes,r)}else i(e.shapes,n)}}if(this.isSkinnedMesh&&(r.bindMode=this.bindMode,r.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(i(e.skeletons,this.skeleton),r.skeleton=this.skeleton.uuid)),this.material!==void 0){if(Array.isArray(this.material)){let t=[];for(let n=0,r=this.material.length;n<r;n++)t.push(i(e.materials,this.material[n]));r.material=t}else r.material=i(e.materials,this.material)}if(this.children.length>0){r.children=[];for(let t=0;t<this.children.length;t++)r.children.push(this.children[t].toJSON(e).object)}if(this.animations.length>0){r.animations=[];for(let t=0;t<this.animations.length;t++){let n=this.animations[t];r.animations.push(i(e.animations,n))}}if(t){let t=a(e.geometries),r=a(e.materials),i=a(e.textures),o=a(e.images),s=a(e.shapes),c=a(e.skeletons),l=a(e.animations),u=a(e.nodes);t.length>0&&(n.geometries=t),r.length>0&&(n.materials=r),i.length>0&&(n.textures=i),o.length>0&&(n.images=o),s.length>0&&(n.shapes=s),c.length>0&&(n.skeletons=c),l.length>0&&(n.animations=l),u.length>0&&(n.nodes=u)}return n.object=r,n;function a(e){let t=[];for(let n in e){let r=e[n];delete r.metadata,t.push(r)}return t}}clone(e){return new this.constructor().copy(this,e)}copy(e,t=!0){if(this.name=e.name,this.up.copy(e.up),this.position.copy(e.position),this.rotation.order=e.rotation.order,this.quaternion.copy(e.quaternion),this.scale.copy(e.scale),this.pivot=e.pivot===null?null:e.pivot.clone(),this.matrix.copy(e.matrix),this.matrixWorld.copy(e.matrixWorld),this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrixWorldAutoUpdate=e.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=e.matrixWorldNeedsUpdate,this.layers.mask=e.layers.mask,this.visible=e.visible,this.castShadow=e.castShadow,this.receiveShadow=e.receiveShadow,this.frustumCulled=e.frustumCulled,this.renderOrder=e.renderOrder,this.static=e.static,this.animations=e.animations.slice(),this.userData=JSON.parse(JSON.stringify(e.userData)),t===!0)for(let t=0;t<e.children.length;t++){let n=e.children[t];this.add(n.clone())}return this}dispose(){this.dispatchEvent({type:`dispose`})}};An.DEFAULT_UP=new V(0,1,0),An.DEFAULT_MATRIX_AUTO_UPDATE=!0,An.DEFAULT_MATRIX_WORLD_AUTO_UPDATE=!0;var jn=class extends An{constructor(){super(),this.isGroup=!0,this.type=`Group`}},Mn={type:`move`},Nn=class{constructor(){this._targetRay=null,this._grip=null,this._hand=null}getHandSpace(){return this._hand===null&&(this._hand=new jn,this._hand.matrixAutoUpdate=!1,this._hand.visible=!1,this._hand.joints={},this._hand.inputState={pinching:!1}),this._hand}getTargetRaySpace(){return this._targetRay===null&&(this._targetRay=new jn,this._targetRay.matrixAutoUpdate=!1,this._targetRay.visible=!1,this._targetRay.hasLinearVelocity=!1,this._targetRay.linearVelocity=new V,this._targetRay.hasAngularVelocity=!1,this._targetRay.angularVelocity=new V),this._targetRay}getGripSpace(){return this._grip===null&&(this._grip=new jn,this._grip.matrixAutoUpdate=!1,this._grip.visible=!1,this._grip.hasLinearVelocity=!1,this._grip.linearVelocity=new V,this._grip.hasAngularVelocity=!1,this._grip.angularVelocity=new V,this._grip.eventsEnabled=!1),this._grip}dispatchEvent(e){return this._targetRay!==null&&this._targetRay.dispatchEvent(e),this._grip!==null&&this._grip.dispatchEvent(e),this._hand!==null&&this._hand.dispatchEvent(e),this}connect(e){if(e&&e.hand){let t=this._hand;if(t)for(let n of e.hand.values())this._getHandJoint(t,n)}return this.dispatchEvent({type:`connected`,data:e}),this}disconnect(e){return this.dispatchEvent({type:`disconnected`,data:e}),this._targetRay!==null&&(this._targetRay.visible=!1),this._grip!==null&&(this._grip.visible=!1),this._hand!==null&&(this._hand.visible=!1),this}update(e,t,n){let r=null,i=null,a=null,o=this._targetRay,s=this._grip,c=this._hand;if(e&&t.session.visibilityState!==`visible-blurred`){if(c&&e.hand){a=!0;for(let r of e.hand.values()){let e=t.getJointPose(r,n),i=this._getHandJoint(c,r);e!==null&&(i.matrix.fromArray(e.transform.matrix),i.matrix.decompose(i.position,i.quaternion,i.scale),i.matrixWorldNeedsUpdate=!0,i.jointRadius=e.radius),i.visible=e!==null}let r=c.joints[`index-finger-tip`],i=c.joints[`thumb-tip`],o=r.position.distanceTo(i.position);c.inputState.pinching&&o>.025?(c.inputState.pinching=!1,this.dispatchEvent({type:`pinchend`,handedness:e.handedness,target:this})):!c.inputState.pinching&&o<=.015&&(c.inputState.pinching=!0,this.dispatchEvent({type:`pinchstart`,handedness:e.handedness,target:this}))}else s!==null&&e.gripSpace&&(i=t.getPose(e.gripSpace,n),i!==null&&(s.matrix.fromArray(i.transform.matrix),s.matrix.decompose(s.position,s.quaternion,s.scale),s.matrixWorldNeedsUpdate=!0,i.linearVelocity?(s.hasLinearVelocity=!0,s.linearVelocity.copy(i.linearVelocity)):s.hasLinearVelocity=!1,i.angularVelocity?(s.hasAngularVelocity=!0,s.angularVelocity.copy(i.angularVelocity)):s.hasAngularVelocity=!1,s.eventsEnabled&&s.dispatchEvent({type:`gripUpdated`,data:e,target:this})));o!==null&&(r=t.getPose(e.targetRaySpace,n),r===null&&i!==null&&(r=i),r!==null&&(o.matrix.fromArray(r.transform.matrix),o.matrix.decompose(o.position,o.quaternion,o.scale),o.matrixWorldNeedsUpdate=!0,r.linearVelocity?(o.hasLinearVelocity=!0,o.linearVelocity.copy(r.linearVelocity)):o.hasLinearVelocity=!1,r.angularVelocity?(o.hasAngularVelocity=!0,o.angularVelocity.copy(r.angularVelocity)):o.hasAngularVelocity=!1,this.dispatchEvent(Mn)))}return o!==null&&(o.visible=r!==null),s!==null&&(s.visible=i!==null),c!==null&&(c.visible=a!==null),this}_getHandJoint(e,t){if(e.joints[t.jointName]===void 0){let n=new jn;n.matrixAutoUpdate=!1,n.visible=!1,e.joints[t.jointName]=n,e.add(n)}return e.joints[t.jointName]}},Pn={aliceblue:0xf0f8ff,antiquewhite:0xfaebd7,aqua:65535,aquamarine:8388564,azure:0xf0ffff,beige:0xf5f5dc,bisque:0xffe4c4,black:0,blanchedalmond:0xffebcd,blue:255,blueviolet:9055202,brown:0xa52a2a,burlywood:0xdeb887,cadetblue:6266528,chartreuse:8388352,chocolate:0xd2691e,coral:0xff7f50,cornflowerblue:6591981,cornsilk:0xfff8dc,crimson:0xdc143c,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:0xb8860b,darkgray:0xa9a9a9,darkgreen:25600,darkgrey:0xa9a9a9,darkkhaki:0xbdb76b,darkmagenta:9109643,darkolivegreen:5597999,darkorange:0xff8c00,darkorchid:0x9932cc,darkred:9109504,darksalmon:0xe9967a,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:0xff1493,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:0xb22222,floralwhite:0xfffaf0,forestgreen:2263842,fuchsia:0xff00ff,gainsboro:0xdcdcdc,ghostwhite:0xf8f8ff,gold:0xffd700,goldenrod:0xdaa520,gray:8421504,green:32768,greenyellow:0xadff2f,grey:8421504,honeydew:0xf0fff0,hotpink:0xff69b4,indianred:0xcd5c5c,indigo:4915330,ivory:0xfffff0,khaki:0xf0e68c,lavender:0xe6e6fa,lavenderblush:0xfff0f5,lawngreen:8190976,lemonchiffon:0xfffacd,lightblue:0xadd8e6,lightcoral:0xf08080,lightcyan:0xe0ffff,lightgoldenrodyellow:0xfafad2,lightgray:0xd3d3d3,lightgreen:9498256,lightgrey:0xd3d3d3,lightpink:0xffb6c1,lightsalmon:0xffa07a,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:0xb0c4de,lightyellow:0xffffe0,lime:65280,limegreen:3329330,linen:0xfaf0e6,magenta:0xff00ff,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:0xba55d3,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:0xc71585,midnightblue:1644912,mintcream:0xf5fffa,mistyrose:0xffe4e1,moccasin:0xffe4b5,navajowhite:0xffdead,navy:128,oldlace:0xfdf5e6,olive:8421376,olivedrab:7048739,orange:0xffa500,orangered:0xff4500,orchid:0xda70d6,palegoldenrod:0xeee8aa,palegreen:0x98fb98,paleturquoise:0xafeeee,palevioletred:0xdb7093,papayawhip:0xffefd5,peachpuff:0xffdab9,peru:0xcd853f,pink:0xffc0cb,plum:0xdda0dd,powderblue:0xb0e0e6,purple:8388736,rebeccapurple:6697881,red:0xff0000,rosybrown:0xbc8f8f,royalblue:4286945,saddlebrown:9127187,salmon:0xfa8072,sandybrown:0xf4a460,seagreen:3050327,seashell:0xfff5ee,sienna:0xa0522d,silver:0xc0c0c0,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:0xfffafa,springgreen:65407,steelblue:4620980,tan:0xd2b48c,teal:32896,thistle:0xd8bfd8,tomato:0xff6347,turquoise:4251856,violet:0xee82ee,wheat:0xf5deb3,white:0xffffff,whitesmoke:0xf5f5f5,yellow:0xffff00,yellowgreen:0x9acd32},Fn={h:0,s:0,l:0},In={h:0,s:0,l:0};function Ln(e,t,n){return n<0&&(n+=1),n>1&&--n,n<1/6?e+(t-e)*6*n:n<.5?t:n<2/3?e+(t-e)*6*(2/3-n):e}var U=class{constructor(e,t,n){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(e,t,n)}set(e,t,n){if(t===void 0&&n===void 0){let t=e;t&&t.isColor?this.copy(t):typeof t==`number`?this.setHex(t):typeof t==`string`&&this.setStyle(t)}else this.setRGB(e,t,n);return this}setScalar(e){return this.r=e,this.g=e,this.b=e,this}setHex(e,t=Ve){return e=Math.floor(e),this.r=(e>>16&255)/255,this.g=(e>>8&255)/255,this.b=(e&255)/255,Bt.colorSpaceToWorking(this,t),this}setRGB(e,t,n,r=Bt.workingColorSpace){return this.r=e,this.g=t,this.b=n,Bt.colorSpaceToWorking(this,r),this}setHSL(e,t,n,r=Bt.workingColorSpace){if(e=dt(e,1),t=z(t,0,1),n=z(n,0,1),t===0)this.r=this.g=this.b=n;else{let r=n<=.5?n*(1+t):n+t-n*t,i=2*n-r;this.r=Ln(i,r,e+1/3),this.g=Ln(i,r,e),this.b=Ln(i,r,e-1/3)}return Bt.colorSpaceToWorking(this,r),this}setStyle(e,t=Ve){function n(t){t!==void 0&&parseFloat(t)<1&&L(`Color: Alpha component of `+e+` will be ignored.`)}let r;if(r=/^(\w+)\(([^\)]*)\)/.exec(e)){let i,a=r[1],o=r[2];switch(a){case`rgb`:case`rgba`:if(i=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d+(?:\.\d+)?|\.\d+)\s*)?$/.exec(o))return n(i[4]),this.setRGB(Math.min(255,parseInt(i[1],10))/255,Math.min(255,parseInt(i[2],10))/255,Math.min(255,parseInt(i[3],10))/255,t);if(i=/^\s*(\d+(?:\.\d+)?|\.\d+)\%\s*,\s*(\d+(?:\.\d+)?|\.\d+)\%\s*,\s*(\d+(?:\.\d+)?|\.\d+)\%\s*(?:,\s*(\d+(?:\.\d+)?|\.\d+)\s*)?$/.exec(o))return n(i[4]),this.setRGB(Math.min(100,parseFloat(i[1]))/100,Math.min(100,parseFloat(i[2]))/100,Math.min(100,parseFloat(i[3]))/100,t);break;case`hsl`:case`hsla`:if(i=/^\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*,\s*(\d+(?:\.\d+)?|\.\d+)\%\s*,\s*(\d+(?:\.\d+)?|\.\d+)\%\s*(?:,\s*(\d+(?:\.\d+)?|\.\d+)\s*)?$/.exec(o))return n(i[4]),this.setHSL(parseFloat(i[1])/360,parseFloat(i[2])/100,parseFloat(i[3])/100,t);break;default:L(`Color: Unknown color model `+e)}}else if(r=/^\#([A-Fa-f\d]+)$/.exec(e)){let n=r[1],i=n.length;if(i===3)return this.setRGB(parseInt(n.charAt(0),16)/15,parseInt(n.charAt(1),16)/15,parseInt(n.charAt(2),16)/15,t);if(i===6)return this.setHex(parseInt(n,16),t);L(`Color: Invalid hex color `+e)}else if(e&&e.length>0)return this.setColorName(e,t);return this}setColorName(e,t=Ve){let n=Pn[e.toLowerCase()];return n===void 0?L(`Color: Unknown color `+e):this.setHex(n,t),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(e){return this.r=e.r,this.g=e.g,this.b=e.b,this}copySRGBToLinear(e){return this.r=Vt(e.r),this.g=Vt(e.g),this.b=Vt(e.b),this}copyLinearToSRGB(e){return this.r=Ht(e.r),this.g=Ht(e.g),this.b=Ht(e.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(e=Ve){return Bt.workingToColorSpace(Rn.copy(this),e),Math.round(z(Rn.r*255,0,255))*65536+Math.round(z(Rn.g*255,0,255))*256+Math.round(z(Rn.b*255,0,255))}getHexString(e=Ve){return(`000000`+this.getHex(e).toString(16)).slice(-6)}getHSL(e,t=Bt.workingColorSpace){Bt.workingToColorSpace(Rn.copy(this),t);let n=Rn.r,r=Rn.g,i=Rn.b,a=Math.max(n,r,i),o=Math.min(n,r,i),s,c,l=(o+a)/2;if(o===a)s=0,c=0;else{let e=a-o;switch(c=l<=.5?e/(a+o):e/(2-a-o),a){case n:s=(r-i)/e+(r<i?6:0);break;case r:s=(i-n)/e+2;break;case i:s=(n-r)/e+4}s/=6}return e.h=s,e.s=c,e.l=l,e}getRGB(e,t=Bt.workingColorSpace){return Bt.workingToColorSpace(Rn.copy(this),t),e.r=Rn.r,e.g=Rn.g,e.b=Rn.b,e}getStyle(e=Ve){Bt.workingToColorSpace(Rn.copy(this),e);let t=Rn.r,n=Rn.g,r=Rn.b;return e===`srgb`?`rgb(${Math.round(t*255)},${Math.round(n*255)},${Math.round(r*255)})`:`color(${e} ${t.toFixed(3)} ${n.toFixed(3)} ${r.toFixed(3)})`}offsetHSL(e,t,n){return this.getHSL(Fn),this.setHSL(Fn.h+e,Fn.s+t,Fn.l+n)}add(e){return this.r+=e.r,this.g+=e.g,this.b+=e.b,this}addColors(e,t){return this.r=e.r+t.r,this.g=e.g+t.g,this.b=e.b+t.b,this}addScalar(e){return this.r+=e,this.g+=e,this.b+=e,this}sub(e){return this.r=Math.max(0,this.r-e.r),this.g=Math.max(0,this.g-e.g),this.b=Math.max(0,this.b-e.b),this}multiply(e){return this.r*=e.r,this.g*=e.g,this.b*=e.b,this}multiplyScalar(e){return this.r*=e,this.g*=e,this.b*=e,this}lerp(e,t){return this.r+=(e.r-this.r)*t,this.g+=(e.g-this.g)*t,this.b+=(e.b-this.b)*t,this}lerpColors(e,t,n){return this.r=e.r+(t.r-e.r)*n,this.g=e.g+(t.g-e.g)*n,this.b=e.b+(t.b-e.b)*n,this}lerpHSL(e,t){this.getHSL(Fn),e.getHSL(In);let n=mt(Fn.h,In.h,t),r=mt(Fn.s,In.s,t),i=mt(Fn.l,In.l,t);return this.setHSL(n,r,i),this}setFromVector3(e){return this.r=e.x,this.g=e.y,this.b=e.z,this}applyMatrix3(e){let t=this.r,n=this.g,r=this.b,i=e.elements;return this.r=i[0]*t+i[3]*n+i[6]*r,this.g=i[1]*t+i[4]*n+i[7]*r,this.b=i[2]*t+i[5]*n+i[8]*r,this}equals(e){return e.r===this.r&&e.g===this.g&&e.b===this.b}fromArray(e,t=0){return this.r=e[t],this.g=e[t+1],this.b=e[t+2],this}toArray(e=[],t=0){return e[t]=this.r,e[t+1]=this.g,e[t+2]=this.b,e}fromBufferAttribute(e,t){return this.r=e.getX(t),this.g=e.getY(t),this.b=e.getZ(t),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}},Rn=new U;U.NAMES=Pn;var zn=class extends An{constructor(){super(),this.isScene=!0,this.type=`Scene`,this.background=null,this.environment=null,this.fog=null,this.backgroundBlurriness=0,this.backgroundIntensity=1,this.backgroundRotation=new pn,this.environmentIntensity=1,this.environmentRotation=new pn,this.overrideMaterial=null,typeof __THREE_DEVTOOLS__<`u`&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent(`observe`,{detail:this}))}copy(e,t){return super.copy(e,t),this.background=e.background===null?null:e.background.clone(),this.environment=e.environment===null?null:e.environment.clone(),this.fog=e.fog===null?null:e.fog.clone(),this.backgroundBlurriness=e.backgroundBlurriness,this.backgroundIntensity=e.backgroundIntensity,this.backgroundRotation.copy(e.backgroundRotation),this.environmentIntensity=e.environmentIntensity,this.environmentRotation.copy(e.environmentRotation),this.overrideMaterial=e.overrideMaterial===null?null:e.overrideMaterial.clone(),this.matrixAutoUpdate=e.matrixAutoUpdate,this}toJSON(e){let t=super.toJSON(e);return this.fog!==null&&(t.object.fog=this.fog.toJSON()),t.object.backgroundBlurriness=this.backgroundBlurriness,t.object.backgroundIntensity=this.backgroundIntensity,t.object.backgroundRotation=this.backgroundRotation.toArray(),t.object.environmentIntensity=this.environmentIntensity,t.object.environmentRotation=this.environmentRotation.toArray(),t}},Bn=new V,Vn=new V,Hn=new V,Un=new V,Wn=new V,Gn=new V,Kn=new V,qn=new V,Jn=new V,Yn=new V,Xn=new Zt,Zn=new Zt,Qn=new Zt,$n=class e{constructor(e=new V,t=new V,n=new V){this.a=e,this.b=t,this.c=n}static getNormal(e,t,n,r){r.subVectors(n,t),Bn.subVectors(e,t),r.cross(Bn);let i=r.lengthSq();return i>0?r.multiplyScalar(1/Math.sqrt(i)):r.set(0,0,0)}static getBarycoord(e,t,n,r,i){Bn.subVectors(r,t),Vn.subVectors(n,t),Hn.subVectors(e,t);let a=Bn.dot(Bn),o=Bn.dot(Vn),s=Bn.dot(Hn),c=Vn.dot(Vn),l=Vn.dot(Hn),u=a*c-o*o;if(u===0)return i.set(0,0,0),null;let d=1/u,f=(c*s-o*l)*d,p=(a*l-o*s)*d;return i.set(1-f-p,p,f)}static containsPoint(e,t,n,r){return this.getBarycoord(e,t,n,r,Un)!==null&&Un.x>=0&&Un.y>=0&&Un.x+Un.y<=1}static getInterpolation(e,t,n,r,i,a,o,s){return this.getBarycoord(e,t,n,r,Un)===null?(s.x=0,s.y=0,`z`in s&&(s.z=0),`w`in s&&(s.w=0),null):(s.setScalar(0),s.addScaledVector(i,Un.x),s.addScaledVector(a,Un.y),s.addScaledVector(o,Un.z),s)}static getInterpolatedAttribute(e,t,n,r,i,a){return Xn.setScalar(0),Zn.setScalar(0),Qn.setScalar(0),Xn.fromBufferAttribute(e,t),Zn.fromBufferAttribute(e,n),Qn.fromBufferAttribute(e,r),a.setScalar(0),a.addScaledVector(Xn,i.x),a.addScaledVector(Zn,i.y),a.addScaledVector(Qn,i.z),a}static isFrontFacing(e,t,n,r){return Bn.subVectors(n,t),Vn.subVectors(e,t),Bn.cross(Vn).dot(r)<0}set(e,t,n){return this.a.copy(e),this.b.copy(t),this.c.copy(n),this}setFromPointsAndIndices(e,t,n,r){return this.a.copy(e[t]),this.b.copy(e[n]),this.c.copy(e[r]),this}setFromAttributeAndIndices(e,t,n,r){return this.a.fromBufferAttribute(e,t),this.b.fromBufferAttribute(e,n),this.c.fromBufferAttribute(e,r),this}clone(){return new this.constructor().copy(this)}copy(e){return this.a.copy(e.a),this.b.copy(e.b),this.c.copy(e.c),this}getArea(){return Bn.subVectors(this.c,this.b),Vn.subVectors(this.a,this.b),Bn.cross(Vn).length()*.5}getMidpoint(e){return e.addVectors(this.a,this.b).add(this.c).multiplyScalar(1/3)}getNormal(t){return e.getNormal(this.a,this.b,this.c,t)}getPlane(e){return e.setFromCoplanarPoints(this.a,this.b,this.c)}getBarycoord(t,n){return e.getBarycoord(t,this.a,this.b,this.c,n)}getInterpolation(t,n,r,i,a){return e.getInterpolation(t,this.a,this.b,this.c,n,r,i,a)}containsPoint(t){return e.containsPoint(t,this.a,this.b,this.c)}isFrontFacing(t){return e.isFrontFacing(this.a,this.b,this.c,t)}intersectsBox(e){return e.intersectsTriangle(this)}closestPointToPoint(e,t){let n=this.a,r=this.b,i=this.c,a,o;Wn.subVectors(r,n),Gn.subVectors(i,n),qn.subVectors(e,n);let s=Wn.dot(qn),c=Gn.dot(qn);if(s<=0&&c<=0)return t.copy(n);Jn.subVectors(e,r);let l=Wn.dot(Jn),u=Gn.dot(Jn);if(l>=0&&u<=l)return t.copy(r);let d=s*u-l*c;if(d<=0&&s>=0&&l<=0&&s-l>0)return a=s/(s-l),t.copy(n).addScaledVector(Wn,a);Yn.subVectors(e,i);let f=Wn.dot(Yn),p=Gn.dot(Yn);if(p>=0&&f<=p)return t.copy(i);let m=f*c-s*p;if(m<=0&&c>=0&&p<=0)return o=c/(c-p),t.copy(n).addScaledVector(Gn,o);let h=l*p-f*u;if(h<=0&&u-l>=0&&f-p>=0)return Kn.subVectors(i,r),o=(u-l)/(u-l+(f-p)),t.copy(r).addScaledVector(Kn,o);let g=1/(h+m+d);return a=m*g,o=d*g,t.copy(n).addScaledVector(Wn,a).addScaledVector(Gn,o)}equals(e){return e.a.equals(this.a)&&e.b.equals(this.b)&&e.c.equals(this.c)}},er=class{constructor(e=new V(1/0,1/0,1/0),t=new V(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=e,this.max=t}set(e,t){return this.min.copy(e),this.max.copy(t),this}setFromArray(e){this.makeEmpty();for(let t=0,n=e.length;t<n;t+=3)this.expandByPoint(nr.fromArray(e,t));return this}setFromBufferAttribute(e){this.makeEmpty();for(let t=0,n=e.count;t<n;t++)this.expandByPoint(nr.fromBufferAttribute(e,t));return this}setFromPoints(e){this.makeEmpty();for(let t=0,n=e.length;t<n;t++)this.expandByPoint(e[t]);return this}setFromCenterAndSize(e,t){let n=nr.copy(t).multiplyScalar(.5);return this.min.copy(e).sub(n),this.max.copy(e).add(n),this}setFromObject(e,t=!1){return this.makeEmpty(),this.expandByObject(e,t)}clone(){return new this.constructor().copy(this)}copy(e){return this.min.copy(e.min),this.max.copy(e.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(e){return this.isEmpty()?e.set(0,0,0):e.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(e){return this.isEmpty()?e.set(0,0,0):e.subVectors(this.max,this.min)}expandByPoint(e){return this.min.min(e),this.max.max(e),this}expandByVector(e){return this.min.sub(e),this.max.add(e),this}expandByScalar(e){return this.min.addScalar(-e),this.max.addScalar(e),this}expandByObject(e,t=!1){e.updateWorldMatrix(!1,!1);let n=e.geometry;if(n!==void 0){let r=n.getAttribute(`position`);if(t===!0&&r!==void 0&&e.isInstancedMesh!==!0&&e.isBatchedMesh!==!0)for(let t=0,n=r.count;t<n;t++)e.isMesh===!0?e.getVertexPosition(t,nr):nr.fromBufferAttribute(r,t),nr.applyMatrix4(e.matrixWorld),this.expandByPoint(nr);else e.boundingBox===void 0?(n.boundingBox===null&&n.computeBoundingBox(),rr.copy(n.boundingBox)):(e.boundingBox===null&&e.computeBoundingBox(),rr.copy(e.boundingBox)),rr.applyMatrix4(e.matrixWorld),this.union(rr)}let r=e.children;for(let e=0,n=r.length;e<n;e++)this.expandByObject(r[e],t);return this}containsPoint(e){return e.x>=this.min.x&&e.x<=this.max.x&&e.y>=this.min.y&&e.y<=this.max.y&&e.z>=this.min.z&&e.z<=this.max.z}containsBox(e){return this.min.x<=e.min.x&&e.max.x<=this.max.x&&this.min.y<=e.min.y&&e.max.y<=this.max.y&&this.min.z<=e.min.z&&e.max.z<=this.max.z}getParameter(e,t){return t.set((e.x-this.min.x)/(this.max.x-this.min.x),(e.y-this.min.y)/(this.max.y-this.min.y),(e.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(e){return e.max.x>=this.min.x&&e.min.x<=this.max.x&&e.max.y>=this.min.y&&e.min.y<=this.max.y&&e.max.z>=this.min.z&&e.min.z<=this.max.z}intersectsSphere(e){return this.clampPoint(e.center,nr),nr.distanceToSquared(e.center)<=e.radius*e.radius}intersectsPlane(e){let t,n;return e.normal.x>0?(t=e.normal.x*this.min.x,n=e.normal.x*this.max.x):(t=e.normal.x*this.max.x,n=e.normal.x*this.min.x),e.normal.y>0?(t+=e.normal.y*this.min.y,n+=e.normal.y*this.max.y):(t+=e.normal.y*this.max.y,n+=e.normal.y*this.min.y),e.normal.z>0?(t+=e.normal.z*this.min.z,n+=e.normal.z*this.max.z):(t+=e.normal.z*this.max.z,n+=e.normal.z*this.min.z),t<=-e.constant&&n>=-e.constant}intersectsTriangle(e){if(this.isEmpty())return!1;this.getCenter(ur),dr.subVectors(this.max,ur),ir.subVectors(e.a,ur),ar.subVectors(e.b,ur),or.subVectors(e.c,ur),sr.subVectors(ar,ir),cr.subVectors(or,ar),lr.subVectors(ir,or);let t=[0,-sr.z,sr.y,0,-cr.z,cr.y,0,-lr.z,lr.y,sr.z,0,-sr.x,cr.z,0,-cr.x,lr.z,0,-lr.x,-sr.y,sr.x,0,-cr.y,cr.x,0,-lr.y,lr.x,0];return!mr(t,ir,ar,or,dr)||(t=[1,0,0,0,1,0,0,0,1],!mr(t,ir,ar,or,dr))?!1:(fr.crossVectors(sr,cr),t=[fr.x,fr.y,fr.z],mr(t,ir,ar,or,dr))}clampPoint(e,t){return t.copy(e).clamp(this.min,this.max)}distanceToPoint(e){return this.clampPoint(e,nr).distanceTo(e)}getBoundingSphere(e){return this.isEmpty()?e.makeEmpty():(this.getCenter(e.center),e.radius=this.getSize(nr).length()*.5),e}intersect(e){return this.min.max(e.min),this.max.min(e.max),this.isEmpty()&&this.makeEmpty(),this}union(e){return this.min.min(e.min),this.max.max(e.max),this}applyMatrix4(e){return this.isEmpty()||(tr[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(e),tr[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(e),tr[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(e),tr[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(e),tr[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(e),tr[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(e),tr[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(e),tr[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(e),this.setFromPoints(tr)),this}translate(e){return this.min.add(e),this.max.add(e),this}equals(e){return e.min.equals(this.min)&&e.max.equals(this.max)}toJSON(){return{min:this.min.toArray(),max:this.max.toArray()}}fromJSON(e){return this.min.fromArray(e.min),this.max.fromArray(e.max),this}},tr=[new V,new V,new V,new V,new V,new V,new V,new V],nr=new V,rr=new er,ir=new V,ar=new V,or=new V,sr=new V,cr=new V,lr=new V,ur=new V,dr=new V,fr=new V,pr=new V;function mr(e,t,n,r,i){for(let a=0,o=e.length-3;a<=o;a+=3){pr.fromArray(e,a);let o=i.x*Math.abs(pr.x)+i.y*Math.abs(pr.y)+i.z*Math.abs(pr.z),s=t.dot(pr),c=n.dot(pr),l=r.dot(pr);if(Math.max(-Math.max(s,c,l),Math.min(s,c,l))>o)return!1}return!0}var hr=new V,gr=new B,_r=0,vr=class extends at{constructor(e,t,n=!1){if(super(),Array.isArray(e))throw TypeError(`THREE.BufferAttribute: array should be a Typed Array.`);this.isBufferAttribute=!0,Object.defineProperty(this,"id",{value:_r++}),this.name=``,this.array=e,this.itemSize=t,this.count=e===void 0?0:e.length/t,this.normalized=n,this.usage=Ke,this.updateRanges=[],this.gpuType=_,this.version=0,this._normalizationScale=e===void 0?void 0:kt(e)}onUploadCallback(){}set needsUpdate(e){e===!0&&this.version++}setUsage(e){return this.usage=e,this}addUpdateRange(e,t){this.updateRanges.push({start:e,count:t})}clearUpdateRanges(){this.updateRanges.length=0}copy(e){return this.name=e.name,this.array=new e.array.constructor(e.array),this.itemSize=e.itemSize,this.count=e.count,this.normalized=e.normalized,this.usage=e.usage,this.gpuType=e.gpuType,this._normalizationScale=e._normalizationScale,this}copyAt(e,t,n){e*=this.itemSize,n*=t.itemSize;for(let r=0,i=this.itemSize;r<i;r++)this.array[e+r]=t.array[n+r];return this}copyArray(e){return this.array.set(e),this}applyMatrix3(e){if(this.itemSize===2)for(let t=0,n=this.count;t<n;t++)gr.fromBufferAttribute(this,t),gr.applyMatrix3(e),this.setXY(t,gr.x,gr.y);else if(this.itemSize===3)for(let t=0,n=this.count;t<n;t++)hr.fromBufferAttribute(this,t),hr.applyMatrix3(e),this.setXYZ(t,hr.x,hr.y,hr.z);return this}applyMatrix4(e){for(let t=0,n=this.count;t<n;t++)hr.fromBufferAttribute(this,t),hr.applyMatrix4(e),this.setXYZ(t,hr.x,hr.y,hr.z);return this}applyNormalMatrix(e){for(let t=0,n=this.count;t<n;t++)hr.fromBufferAttribute(this,t),hr.applyNormalMatrix(e),this.setXYZ(t,hr.x,hr.y,hr.z);return this}transformDirection(e){for(let t=0,n=this.count;t<n;t++)hr.fromBufferAttribute(this,t),hr.transformDirection(e),this.setXYZ(t,hr.x,hr.y,hr.z);return this}set(e,t=0){return this.array.set(e,t),this}getComponent(e,t){let n=this.array[e*this.itemSize+t];return this.normalized&&(n=this._denormalize(n)),n}setComponent(e,t,n){return this.normalized&&(n=this._normalize(n)),this.array[e*this.itemSize+t]=n,this}getX(e){let t=this.array[e*this.itemSize];return this.normalized&&(t=this._denormalize(t)),t}setX(e,t){return this.normalized&&(t=this._normalize(t)),this.array[e*this.itemSize]=t,this}getY(e){let t=this.array[e*this.itemSize+1];return this.normalized&&(t=this._denormalize(t)),t}setY(e,t){return this.normalized&&(t=this._normalize(t)),this.array[e*this.itemSize+1]=t,this}getZ(e){let t=this.array[e*this.itemSize+2];return this.normalized&&(t=this._denormalize(t)),t}setZ(e,t){return this.normalized&&(t=this._normalize(t)),this.array[e*this.itemSize+2]=t,this}getW(e){let t=this.array[e*this.itemSize+3];return this.normalized&&(t=this._denormalize(t)),t}setW(e,t){return this.normalized&&(t=this._normalize(t)),this.array[e*this.itemSize+3]=t,this}setXY(e,t,n){return e*=this.itemSize,this.normalized&&(t=this._normalize(t),n=this._normalize(n)),this.array[e+0]=t,this.array[e+1]=n,this}setXYZ(e,t,n,r){return e*=this.itemSize,this.normalized&&(t=this._normalize(t),n=this._normalize(n),r=this._normalize(r)),this.array[e+0]=t,this.array[e+1]=n,this.array[e+2]=r,this}setXYZW(e,t,n,r,i){return e*=this.itemSize,this.normalized&&(t=this._normalize(t),n=this._normalize(n),r=this._normalize(r),i=this._normalize(i)),this.array[e+0]=t,this.array[e+1]=n,this.array[e+2]=r,this.array[e+3]=i,this}onUpload(e){return this.onUploadCallback=e,this}clone(){return new this.constructor(this.array,this.itemSize).copy(this)}toJSON(){let e={itemSize:this.itemSize,type:this.array.constructor.name,array:Array.from(this.array),normalized:this.normalized};return e.name=this.name,e.usage=this.usage,e.gpuType=this.gpuType,e}dispose(){this.dispatchEvent({type:`dispose`})}_denormalize(e){let t=this._normalizationScale;return t===void 0?At(e,this.array):Math.max(e/t,-1)}_normalize(e){let t=this._normalizationScale;return t===void 0?jt(e,this.array):Math.round(e*t)}},yr=class extends vr{constructor(e,t,n){super(new Uint16Array(e),t,n)}},br=class extends vr{constructor(e,t,n){super(new Uint32Array(e),t,n)}},xr=class extends vr{constructor(e,t,n){super(new Float32Array(e),t,n)}},Sr=new er,Cr=new V,wr=new V,Tr=class{constructor(e=new V,t=-1){this.isSphere=!0,this.center=e,this.radius=t}set(e,t){return this.center.copy(e),this.radius=t,this}setFromPoints(e,t){let n=this.center;t===void 0?Sr.setFromPoints(e).getCenter(n):n.copy(t);let r=0;for(let t=0,i=e.length;t<i;t++)r=Math.max(r,n.distanceToSquared(e[t]));return this.radius=Math.sqrt(r),this}copy(e){return this.center.copy(e.center),this.radius=e.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(e){return e.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(e){return e.distanceTo(this.center)-this.radius}intersectsSphere(e){let t=this.radius+e.radius;return e.center.distanceToSquared(this.center)<=t*t}intersectsBox(e){return e.intersectsSphere(this)}intersectsPlane(e){return Math.abs(e.distanceToPoint(this.center))<=this.radius}clampPoint(e,t){let n=this.center.distanceToSquared(e);return t.copy(e),n>this.radius*this.radius&&(t.sub(this.center).normalize(),t.multiplyScalar(this.radius).add(this.center)),t}getBoundingBox(e){return this.isEmpty()?(e.makeEmpty(),e):(e.set(this.center,this.center),e.expandByScalar(this.radius),e)}applyMatrix4(e){return this.center.applyMatrix4(e),this.radius*=e.getMaxScaleOnAxis(),this}translate(e){return this.center.add(e),this}expandByPoint(e){if(this.isEmpty())return this.center.copy(e),this.radius=0,this;Cr.subVectors(e,this.center);let t=Cr.lengthSq();if(t>this.radius*this.radius){let e=Math.sqrt(t),n=(e-this.radius)*.5;this.center.addScaledVector(Cr,n/e),this.radius+=n}return this}union(e){return e.isEmpty()?this:this.isEmpty()?(this.copy(e),this):(this.center.equals(e.center)===!0?this.radius=Math.max(this.radius,e.radius):(wr.subVectors(e.center,this.center).setLength(e.radius),this.expandByPoint(Cr.copy(e.center).add(wr)),this.expandByPoint(Cr.copy(e.center).sub(wr))),this)}equals(e){return e.center.equals(this.center)&&e.radius===this.radius}clone(){return new this.constructor().copy(this)}toJSON(){return{radius:this.radius,center:this.center.toArray()}}fromJSON(e){return this.radius=e.radius,this.center.fromArray(e.center),this}},Er=0,Dr=new nn,Or=new An,kr=new V,Ar=new er,jr=new er,Mr=new V,Nr=class e extends at{constructor(){super(),this.isBufferGeometry=!0,Object.defineProperty(this,"id",{value:Er++}),this.uuid=ut(),this.name=``,this.type=`BufferGeometry`,this.index=null,this.indirect=null,this.indirectOffset=0,this.attributes={},this.morphAttributes={},this.morphTargetsRelative=!1,this.groups=[],this.boundingBox=null,this.boundingSphere=null,this.drawRange={start:0,count:1/0},this.userData={},this._transformed=!1}getIndex(){return this.index}setIndex(e){return this.index=Array.isArray(e)?new(Ye(e)?br:yr)(e,1):e,this}setIndirect(e,t=0){return this.indirect=e,this.indirectOffset=t,this}getIndirect(){return this.indirect}getAttribute(e){return this.attributes[e]}setAttribute(e,t){return this.attributes[e]=t,this}deleteAttribute(e){return delete this.attributes[e],this}hasAttribute(e){return this.attributes[e]!==void 0}addGroup(e,t,n=0){this.groups.push({start:e,count:t,materialIndex:n})}clearGroups(){this.groups=[]}setDrawRange(e,t){this.drawRange.start=e,this.drawRange.count=t}applyMatrix4(e){let t=this.attributes.position;t!==void 0&&(t.applyMatrix4(e),t.needsUpdate=!0);let n=this.attributes.normal;if(n!==void 0){let t=new H().getNormalMatrix(e);n.applyNormalMatrix(t),n.needsUpdate=!0}let r=this.attributes.tangent;return r!==void 0&&(r.transformDirection(e),r.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this._transformed=!0,this}applyQuaternion(e){return Dr.makeRotationFromQuaternion(e),this.applyMatrix4(Dr),this}rotateX(e){return Dr.makeRotationX(e),this.applyMatrix4(Dr),this}rotateY(e){return Dr.makeRotationY(e),this.applyMatrix4(Dr),this}rotateZ(e){return Dr.makeRotationZ(e),this.applyMatrix4(Dr),this}translate(e,t,n){return Dr.makeTranslation(e,t,n),this.applyMatrix4(Dr),this}scale(e,t,n){return Dr.makeScale(e,t,n),this.applyMatrix4(Dr),this}lookAt(e){return Or.lookAt(e),Or.updateMatrix(),this.applyMatrix4(Or.matrix),this}center(){return this.computeBoundingBox(),this.boundingBox.getCenter(kr).negate(),this.translate(kr.x,kr.y,kr.z),this}setFromPoints(e){let t=this.getAttribute(`position`);if(t===void 0){let t=[];for(let n=0,r=e.length;n<r;n++){let r=e[n];t.push(r.x,r.y,r.z||0)}this.setAttribute(`position`,new xr(t,3))}else{let n=Math.min(e.length,t.count);for(let r=0;r<n;r++){let n=e[r];t.setXYZ(r,n.x,n.y,n.z||0)}e.length>t.count&&L(`BufferGeometry: Buffer size too small for points data. Use .dispose() and create a new geometry.`),t.needsUpdate=!0}return this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new er);let e=this.attributes.position,t=this.morphAttributes.position;if(e&&e.isGLBufferAttribute)R(`BufferGeometry.computeBoundingBox(): GLBufferAttribute requires a manual bounding box.`,this),this.boundingBox.set(new V(-1/0,-1/0,-1/0),new V(1/0,1/0,1/0));else{if(e!==void 0){if(this.boundingBox.setFromBufferAttribute(e),t)for(let e=0,n=t.length;e<n;e++){let n=t[e];Ar.setFromBufferAttribute(n),this.morphTargetsRelative?(Mr.addVectors(this.boundingBox.min,Ar.min),this.boundingBox.expandByPoint(Mr),Mr.addVectors(this.boundingBox.max,Ar.max),this.boundingBox.expandByPoint(Mr)):(this.boundingBox.expandByPoint(Ar.min),this.boundingBox.expandByPoint(Ar.max))}}else this.boundingBox.makeEmpty();(isNaN(this.boundingBox.min.x)||isNaN(this.boundingBox.min.y)||isNaN(this.boundingBox.min.z))&&R(`BufferGeometry.computeBoundingBox(): Computed min/max have NaN values. The "position" attribute is likely to have NaN values.`,this)}}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new Tr);let e=this.attributes.position,t=this.morphAttributes.position;if(e&&e.isGLBufferAttribute)R(`BufferGeometry.computeBoundingSphere(): GLBufferAttribute requires a manual bounding sphere.`,this),this.boundingSphere.set(new V,1/0);else if(e){let n=this.boundingSphere.center;if(Ar.setFromBufferAttribute(e),t)for(let e=0,n=t.length;e<n;e++){let n=t[e];jr.setFromBufferAttribute(n),this.morphTargetsRelative?(Mr.addVectors(Ar.min,jr.min),Ar.expandByPoint(Mr),Mr.addVectors(Ar.max,jr.max),Ar.expandByPoint(Mr)):(Ar.expandByPoint(jr.min),Ar.expandByPoint(jr.max))}Ar.getCenter(n);let r=0;for(let t=0,i=e.count;t<i;t++)Mr.fromBufferAttribute(e,t),r=Math.max(r,n.distanceToSquared(Mr));if(t)for(let i=0,a=t.length;i<a;i++){let a=t[i],o=this.morphTargetsRelative;for(let t=0,i=a.count;t<i;t++)Mr.fromBufferAttribute(a,t),o&&(kr.fromBufferAttribute(e,t),Mr.add(kr)),r=Math.max(r,n.distanceToSquared(Mr))}this.boundingSphere.radius=Math.sqrt(r),isNaN(this.boundingSphere.radius)&&R(`BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values.`,this)}}computeTangents(){let e=this.index,t=this.attributes;if(e===null||t.position===void 0||t.normal===void 0||t.uv===void 0){R(`BufferGeometry: .computeTangents() failed. Missing required attributes (index, position, normal or uv)`);return}let n=t.position,r=t.normal,i=t.uv,a=this.getAttribute(`tangent`);(a===void 0||a.count!==n.count)&&(a=new vr(new Float32Array(4*n.count),4),this.setAttribute(`tangent`,a));let o=[],s=[],c=new Uint8Array(n.count);for(let e=0;e<n.count;e++)o[e]=new V,s[e]=new V;let l=new V,u=new V,d=new V,f=new B,p=new B,m=new B,h=new V,g=new V;function _(e,t,r){c[e]=c[t]=c[r]=1,l.fromBufferAttribute(n,e),u.fromBufferAttribute(n,t),d.fromBufferAttribute(n,r),f.fromBufferAttribute(i,e),p.fromBufferAttribute(i,t),m.fromBufferAttribute(i,r),u.sub(l),d.sub(l),p.sub(f),m.sub(f);let a=1/(p.x*m.y-m.x*p.y);isFinite(a)&&(h.copy(u).multiplyScalar(m.y).addScaledVector(d,-p.y).multiplyScalar(a),g.copy(d).multiplyScalar(p.x).addScaledVector(u,-m.x).multiplyScalar(a),o[e].add(h),o[t].add(h),o[r].add(h),s[e].add(g),s[t].add(g),s[r].add(g))}let v=this.groups;v.length===0&&(v=[{start:0,count:e.count}]);for(let t=0,n=v.length;t<n;++t){let n=v[t],r=n.start,i=n.count;for(let t=r,n=r+i;t<n;t+=3)_(e.getX(t+0),e.getX(t+1),e.getX(t+2))}let y=new V,b=new V,x=new V,S=new V;function C(e){x.fromBufferAttribute(r,e),S.copy(x);let t=o[e];y.copy(t),y.sub(x.multiplyScalar(x.dot(t))).normalize(),b.crossVectors(S,t);let n=b.dot(s[e])<0?-1:1;a.setXYZW(e,y.x,y.y,y.z,n)}for(let e=0,t=n.count;e<t;++e)c[e]&&C(e);this._transformed=!0}computeVertexNormals(){let e=this.index,t=this.getAttribute(`position`);if(t!==void 0){let n=this.getAttribute(`normal`);if(n===void 0||n.count!==t.count)n=new vr(new Float32Array(t.count*3),3),this.setAttribute(`normal`,n);else for(let e=0,t=n.count;e<t;e++)n.setXYZ(e,0,0,0);let r=new V,i=new V,a=new V,o=new V,s=new V,c=new V,l=new V,u=new V;if(e)for(let d=0,f=e.count;d<f;d+=3){let f=e.getX(d+0),p=e.getX(d+1),m=e.getX(d+2);r.fromBufferAttribute(t,f),i.fromBufferAttribute(t,p),a.fromBufferAttribute(t,m),l.subVectors(a,i),u.subVectors(r,i),l.cross(u),o.fromBufferAttribute(n,f),s.fromBufferAttribute(n,p),c.fromBufferAttribute(n,m),o.add(l),s.add(l),c.add(l),n.setXYZ(f,o.x,o.y,o.z),n.setXYZ(p,s.x,s.y,s.z),n.setXYZ(m,c.x,c.y,c.z)}else for(let e=0,o=t.count;e<o;e+=3)r.fromBufferAttribute(t,e+0),i.fromBufferAttribute(t,e+1),a.fromBufferAttribute(t,e+2),l.subVectors(a,i),u.subVectors(r,i),l.cross(u),n.setXYZ(e+0,l.x,l.y,l.z),n.setXYZ(e+1,l.x,l.y,l.z),n.setXYZ(e+2,l.x,l.y,l.z);this.normalizeNormals(),n.needsUpdate=!0}}normalizeNormals(){let e=this.attributes.normal;for(let t=0,n=e.count;t<n;t++)Mr.fromBufferAttribute(e,t),Mr.normalize(),e.setXYZ(t,Mr.x,Mr.y,Mr.z)}toNonIndexed(){function t(e,t){let n=e.array,r=e.itemSize,i=e.normalized,a=new n.constructor(t.length*r),o=0,s=0;for(let i=0,c=t.length;i<c;i++){o=e.isInterleavedBufferAttribute?t[i]*e.data.stride+e.offset:t[i]*r;for(let e=0;e<r;e++)a[s++]=n[o++]}return new vr(a,r,i)}if(this.index===null)return L(`BufferGeometry.toNonIndexed(): BufferGeometry is already non-indexed.`),this;let n=new e,r=this.index.array,i=this.attributes;for(let e in i){let a=t(i[e],r);n.setAttribute(e,a)}let a=this.morphAttributes;for(let e in a){let i=[],o=a[e];for(let e=0,n=o.length;e<n;e++){let n=t(o[e],r);i.push(n)}n.morphAttributes[e]=i}n.morphTargetsRelative=this.morphTargetsRelative;let o=this.groups;for(let e=0,t=o.length;e<t;e++){let t=o[e];n.addGroup(t.start,t.count,t.materialIndex)}return n}toJSON(){let e={metadata:{version:4.7,type:`BufferGeometry`,generator:`BufferGeometry.toJSON`}};if(e.uuid=this.uuid,e.type=this.parameters!==void 0&&this._transformed===!0?`BufferGeometry`:this.type,e.name=this.name,Object.keys(this.userData).length>0&&(e.userData=this.userData),this.parameters!==void 0&&this._transformed!==!0){let t=this.parameters;for(let n in t)t[n]!==void 0&&(e[n]=t[n]);return e}e.data={attributes:{}};let t=this.index;t!==null&&(e.data.index={type:t.array.constructor.name,array:Array.prototype.slice.call(t.array)});let n=this.attributes;for(let t in n){let r=n[t];e.data.attributes[t]=r.toJSON(e.data)}let r={},i=!1;for(let t in this.morphAttributes){let n=this.morphAttributes[t],a=[];for(let t=0,r=n.length;t<r;t++){let r=n[t];a.push(r.toJSON(e.data))}a.length>0&&(r[t]=a,i=!0)}i&&(e.data.morphAttributes=r,e.data.morphTargetsRelative=this.morphTargetsRelative);let a=this.groups;a.length>0&&(e.data.groups=JSON.parse(JSON.stringify(a)));let o=this.boundingSphere;return o!==null&&(e.data.boundingSphere=o.toJSON()),e}clone(){return new this.constructor().copy(this)}copy(e){this.index=null,this.attributes={},this.morphAttributes={},this.groups=[],this.boundingBox=null,this.boundingSphere=null;let t={};this.name=e.name;let n=e.index;n!==null&&this.setIndex(n.clone());let r=e.attributes;for(let e in r){let n=r[e];this.setAttribute(e,n.clone(t))}let i=e.morphAttributes;for(let e in i){let n=[],r=i[e];for(let e=0,i=r.length;e<i;e++)n.push(r[e].clone(t));this.morphAttributes[e]=n}this.morphTargetsRelative=e.morphTargetsRelative;let a=e.groups;for(let e=0,t=a.length;e<t;e++){let t=a[e];this.addGroup(t.start,t.count,t.materialIndex)}let o=e.boundingBox;o!==null&&(this.boundingBox=o.clone());let s=e.boundingSphere;return s!==null&&(this.boundingSphere=s.clone()),this.drawRange.start=e.drawRange.start,this.drawRange.count=e.drawRange.count,this.userData=e.userData,this._transformed=e._transformed,this}dispose(){this.dispatchEvent({type:`dispose`})}},Pr=class{constructor(e,t){this.isInterleavedBuffer=!0,this.array=e,this.stride=t,this.count=e===void 0?0:e.length/t,this.usage=Ke,this.updateRanges=[],this.version=0,this.uuid=ut()}onUploadCallback(){}set needsUpdate(e){e===!0&&this.version++}setUsage(e){return this.usage=e,this}addUpdateRange(e,t){this.updateRanges.push({start:e,count:t})}clearUpdateRanges(){this.updateRanges.length=0}copy(e){return this.array=new e.array.constructor(e.array),this.count=e.count,this.stride=e.stride,this.usage=e.usage,this}copyAt(e,t,n){e*=this.stride,n*=t.stride;for(let r=0,i=this.stride;r<i;r++)this.array[e+r]=t.array[n+r];return this}set(e,t=0){return this.array.set(e,t),this}clone(e){e.arrayBuffers===void 0&&(e.arrayBuffers={});let t=Fr(this.array);e.arrayBuffers[t]===void 0&&(e.arrayBuffers[t]=this.array.slice(0).buffer);let n=new this.array.constructor(e.arrayBuffers[t]),r=new this.constructor(n,this.stride);return r.setUsage(this.usage),r}onUpload(e){return this.onUploadCallback=e,this}toJSON(e){e.arrayBuffers===void 0&&(e.arrayBuffers={});let t=Fr(this.array);e.arrayBuffers[t]===void 0&&(e.arrayBuffers[t]=Array.from(new Uint32Array(this.array.slice(0).buffer)));let n={uuid:this.uuid,buffer:t,type:this.array.constructor.name,stride:this.stride};return n.usage=this.usage,n}};function Fr(e){return e.buffer._uuid===void 0&&(e.buffer._uuid=ut()),e.byteOffset===0&&e.byteLength===e.buffer.byteLength?e.buffer._uuid:e.buffer._uuid+`:`+e.byteOffset+`:`+e.byteLength}var Ir=new V,Lr=class e{constructor(e,t,n,r=!1){this.isInterleavedBufferAttribute=!0,this.name=``,this.data=e,this.itemSize=t,this.offset=n,this.normalized=r,this._normalizationScale=e===void 0?void 0:kt(e.array)}get count(){return this.data.count}get array(){return this.data.array}set needsUpdate(e){this.data.needsUpdate=e}applyMatrix4(e){for(let t=0,n=this.data.count;t<n;t++)Ir.fromBufferAttribute(this,t),Ir.applyMatrix4(e),this.setXYZ(t,Ir.x,Ir.y,Ir.z);return this}applyNormalMatrix(e){for(let t=0,n=this.count;t<n;t++)Ir.fromBufferAttribute(this,t),Ir.applyNormalMatrix(e),this.setXYZ(t,Ir.x,Ir.y,Ir.z);return this}transformDirection(e){for(let t=0,n=this.count;t<n;t++)Ir.fromBufferAttribute(this,t),Ir.transformDirection(e),this.setXYZ(t,Ir.x,Ir.y,Ir.z);return this}getComponent(e,t){let n=this.array[e*this.data.stride+this.offset+t];return this.normalized&&(n=this._denormalize(n)),n}setComponent(e,t,n){return this.normalized&&(n=this._normalize(n)),this.data.array[e*this.data.stride+this.offset+t]=n,this}setX(e,t){return this.normalized&&(t=this._normalize(t)),this.data.array[e*this.data.stride+this.offset]=t,this}setY(e,t){return this.normalized&&(t=this._normalize(t)),this.data.array[e*this.data.stride+this.offset+1]=t,this}setZ(e,t){return this.normalized&&(t=this._normalize(t)),this.data.array[e*this.data.stride+this.offset+2]=t,this}setW(e,t){return this.normalized&&(t=this._normalize(t)),this.data.array[e*this.data.stride+this.offset+3]=t,this}getX(e){let t=this.data.array[e*this.data.stride+this.offset];return this.normalized&&(t=this._denormalize(t)),t}getY(e){let t=this.data.array[e*this.data.stride+this.offset+1];return this.normalized&&(t=this._denormalize(t)),t}getZ(e){let t=this.data.array[e*this.data.stride+this.offset+2];return this.normalized&&(t=this._denormalize(t)),t}getW(e){let t=this.data.array[e*this.data.stride+this.offset+3];return this.normalized&&(t=this._denormalize(t)),t}setXY(e,t,n){return e=e*this.data.stride+this.offset,this.normalized&&(t=this._normalize(t),n=this._normalize(n)),this.data.array[e+0]=t,this.data.array[e+1]=n,this}setXYZ(e,t,n,r){return e=e*this.data.stride+this.offset,this.normalized&&(t=this._normalize(t),n=this._normalize(n),r=this._normalize(r)),this.data.array[e+0]=t,this.data.array[e+1]=n,this.data.array[e+2]=r,this}setXYZW(e,t,n,r,i){return e=e*this.data.stride+this.offset,this.normalized&&(t=this._normalize(t),n=this._normalize(n),r=this._normalize(r),i=this._normalize(i)),this.data.array[e+0]=t,this.data.array[e+1]=n,this.data.array[e+2]=r,this.data.array[e+3]=i,this}clone(t){if(t===void 0){et(`InterleavedBufferAttribute.clone(): Cloning an interleaved buffer attribute will de-interleave buffer data.`);let e=[];for(let t=0;t<this.count;t++){let n=t*this.data.stride+this.offset;for(let t=0;t<this.itemSize;t++)e.push(this.data.array[n+t])}return new vr(new this.array.constructor(e),this.itemSize,this.normalized)}return t.interleavedBuffers===void 0&&(t.interleavedBuffers={}),t.interleavedBuffers[this.data.uuid]===void 0&&(t.interleavedBuffers[this.data.uuid]=this.data.clone(t)),new e(t.interleavedBuffers[this.data.uuid],this.itemSize,this.offset,this.normalized)}toJSON(e){if(e===void 0){et(`InterleavedBufferAttribute.toJSON(): Serializing an interleaved buffer attribute will de-interleave buffer data.`);let e=[];for(let t=0;t<this.count;t++){let n=t*this.data.stride+this.offset;for(let t=0;t<this.itemSize;t++)e.push(this.data.array[n+t])}return{itemSize:this.itemSize,type:this.array.constructor.name,array:e,normalized:this.normalized}}return e.interleavedBuffers===void 0&&(e.interleavedBuffers={}),e.interleavedBuffers[this.data.uuid]===void 0&&(e.interleavedBuffers[this.data.uuid]=this.data.toJSON(e)),{isInterleavedBufferAttribute:!0,itemSize:this.itemSize,data:this.data.uuid,offset:this.offset,normalized:this.normalized}}_denormalize(e){let t=this._normalizationScale;return t===void 0?At(e,this.data.array):Math.max(e/t,-1)}_normalize(e){let t=this._normalizationScale;return t===void 0?jt(e,this.data.array):Math.round(e*t)}},Rr=new V,zr=new V,Br=new H,Vr=class{constructor(e=new V(1,0,0),t=0){this.isPlane=!0,this.normal=e,this.constant=t}set(e,t){return this.normal.copy(e),this.constant=t,this}setComponents(e,t,n,r){return this.normal.set(e,t,n),this.constant=r,this}setFromNormalAndCoplanarPoint(e,t){return this.normal.copy(e),this.constant=-t.dot(this.normal),this}setFromCoplanarPoints(e,t,n){let r=Rr.subVectors(n,t).cross(zr.subVectors(e,t)).normalize();return this.setFromNormalAndCoplanarPoint(r,e),this}copy(e){return this.normal.copy(e.normal),this.constant=e.constant,this}normalize(){let e=1/this.normal.length();return this.normal.multiplyScalar(e),this.constant*=e,this}negate(){return this.constant*=-1,this.normal.negate(),this}distanceToPoint(e){return this.normal.dot(e)+this.constant}distanceToSphere(e){return this.distanceToPoint(e.center)-e.radius}projectPoint(e,t){return t.copy(e).addScaledVector(this.normal,-this.distanceToPoint(e))}intersectLine(e,t,n=!0){let r=e.delta(Rr),i=this.normal.dot(r);if(i===0)return this.distanceToPoint(e.start)===0?t.copy(e.start):null;let a=-(e.start.dot(this.normal)+this.constant)/i;return n===!0&&(a<0||a>1)?null:t.copy(e.start).addScaledVector(r,a)}intersectsLine(e){let t=this.distanceToPoint(e.start),n=this.distanceToPoint(e.end);return t<0&&n>0||n<0&&t>0}intersectsBox(e){return e.intersectsPlane(this)}intersectsSphere(e){return e.intersectsPlane(this)}coplanarPoint(e){return e.copy(this.normal).multiplyScalar(-this.constant)}applyMatrix4(e,t){let n=t||Br.getNormalMatrix(e),r=this.coplanarPoint(Rr).applyMatrix4(e),i=this.normal.applyMatrix3(n).normalize();return this.constant=-r.dot(i),this}translate(e){return this.constant-=e.dot(this.normal),this}equals(e){return e.normal.equals(this.normal)&&e.constant===this.constant}clone(){return new this.constructor().copy(this)}toJSON(){return{normal:this.normal.toArray(),constant:this.constant}}fromJSON(e){return this.normal.fromArray(e.normal),this.constant=e.constant,this}},Hr=0,Ur=class extends at{constructor(){super(),this.isMaterial=!0,Object.defineProperty(this,"id",{value:Hr++}),this.uuid=ut(),this.name=``,this.type=`Material`,this.blending=1,this.side=0,this.vertexColors=!1,this.opacity=1,this.transparent=!1,this.alphaHash=!1,this.blendSrc=204,this.blendDst=205,this.blendEquation=100,this.blendSrcAlpha=null,this.blendDstAlpha=null,this.blendEquationAlpha=null,this.blendColor=new U(0,0,0),this.blendAlpha=0,this.depthFunc=3,this.depthTest=!0,this.depthWrite=!0,this.stencilWriteMask=255,this.stencilFunc=519,this.stencilRef=0,this.stencilFuncMask=255,this.stencilFail=Ge,this.stencilZFail=Ge,this.stencilZPass=Ge,this.stencilWrite=!1,this.clippingPlanes=null,this.clipIntersection=!1,this.clipShadows=!1,this.shadowSide=null,this.colorWrite=!0,this.precision=null,this.polygonOffset=!1,this.polygonOffsetFactor=0,this.polygonOffsetUnits=0,this.dithering=!1,this.alphaToCoverage=!1,this.premultipliedAlpha=!1,this.forceSinglePass=!1,this.allowOverride=!0,this.visible=!0,this.toneMapped=!0,this.userData={},this.version=0,this._alphaTest=0}get alphaTest(){return this._alphaTest}set alphaTest(e){this._alphaTest>0!=e>0&&this.version++,this._alphaTest=e}onBeforeRender(){}onBeforeCompile(){}customProgramCacheKey(){return this.onBeforeCompile.toString()}setValues(e){if(e!==void 0)for(let t in e){let n=e[t];if(n===void 0){L(`Material: parameter '${t}' has value of undefined.`);continue}let r=this[t];r===void 0?L(`Material: '${t}' is not a property of THREE.${this.type}.`):r&&r.isColor?r.set(n):r&&r.isVector2&&n&&n.isVector2||r&&r.isEuler&&n&&n.isEuler||r&&r.isVector3&&n&&n.isVector3?r.copy(n):this[t]=n}}toJSON(e){let t=e===void 0||typeof e==`string`;t&&(e={textures:{},images:{}});let n={metadata:{version:4.7,type:`Material`,generator:`Material.toJSON`}};n.uuid=this.uuid,n.type=this.type,n.blending=this.blending,n.side=this.side,n.shadowSide=this.shadowSide,n.vertexColors=this.vertexColors,n.opacity=this.opacity,n.transparent=this.transparent,n.blendSrc=this.blendSrc,n.blendDst=this.blendDst,n.blendEquation=this.blendEquation,n.blendSrcAlpha=this.blendSrcAlpha,n.blendDstAlpha=this.blendDstAlpha,n.blendEquationAlpha=this.blendEquationAlpha,n.blendColor=this.blendColor.getHex(),n.blendAlpha=this.blendAlpha,n.depthFunc=this.depthFunc,n.depthTest=this.depthTest,n.depthWrite=this.depthWrite,n.colorWrite=this.colorWrite,n.clipIntersection=this.clipIntersection,n.clipShadows=this.clipShadows,n.stencilWriteMask=this.stencilWriteMask,n.stencilFunc=this.stencilFunc,n.stencilRef=this.stencilRef,n.stencilFuncMask=this.stencilFuncMask,n.stencilFail=this.stencilFail,n.stencilZFail=this.stencilZFail,n.stencilZPass=this.stencilZPass,n.stencilWrite=this.stencilWrite,n.polygonOffset=this.polygonOffset,n.polygonOffsetFactor=this.polygonOffsetFactor,n.polygonOffsetUnits=this.polygonOffsetUnits,n.dithering=this.dithering,n.alphaTest=this.alphaTest,n.alphaHash=this.alphaHash,n.alphaToCoverage=this.alphaToCoverage,n.premultipliedAlpha=this.premultipliedAlpha,n.forceSinglePass=this.forceSinglePass,n.allowOverride=this.allowOverride,n.visible=this.visible,n.toneMapped=this.toneMapped,n.name=this.name,this.color&&this.color.isColor&&(n.color=this.color.getHex()),this.roughness!==void 0&&(n.roughness=this.roughness),this.metalness!==void 0&&(n.metalness=this.metalness),this.sheen!==void 0&&(n.sheen=this.sheen),this.sheenColor&&this.sheenColor.isColor&&(n.sheenColor=this.sheenColor.getHex()),this.sheenRoughness!==void 0&&(n.sheenRoughness=this.sheenRoughness),this.emissive&&this.emissive.isColor&&(n.emissive=this.emissive.getHex()),this.emissiveIntensity!==void 0&&(n.emissiveIntensity=this.emissiveIntensity),this.specular&&this.specular.isColor&&(n.specular=this.specular.getHex()),this.specularIntensity!==void 0&&(n.specularIntensity=this.specularIntensity),this.specularColor&&this.specularColor.isColor&&(n.specularColor=this.specularColor.getHex()),this.shininess!==void 0&&(n.shininess=this.shininess),this.clearcoat!==void 0&&(n.clearcoat=this.clearcoat),this.clearcoatRoughness!==void 0&&(n.clearcoatRoughness=this.clearcoatRoughness),this.diffuseRoughness!==void 0&&(n.diffuseRoughness=this.diffuseRoughness),this.diffuseRoughnessMap&&this.diffuseRoughnessMap.isTexture&&(n.diffuseRoughnessMap=this.diffuseRoughnessMap.toJSON(e).uuid),this.clearcoatMap&&this.clearcoatMap.isTexture&&(n.clearcoatMap=this.clearcoatMap.toJSON(e).uuid),this.clearcoatRoughnessMap&&this.clearcoatRoughnessMap.isTexture&&(n.clearcoatRoughnessMap=this.clearcoatRoughnessMap.toJSON(e).uuid),this.clearcoatNormalMap&&this.clearcoatNormalMap.isTexture&&(n.clearcoatNormalMap=this.clearcoatNormalMap.toJSON(e).uuid,n.clearcoatNormalScale=this.clearcoatNormalScale.toArray()),this.sheenColorMap&&this.sheenColorMap.isTexture&&(n.sheenColorMap=this.sheenColorMap.toJSON(e).uuid),this.sheenRoughnessMap&&this.sheenRoughnessMap.isTexture&&(n.sheenRoughnessMap=this.sheenRoughnessMap.toJSON(e).uuid),this.dispersion!==void 0&&(n.dispersion=this.dispersion),this.retroreflectivity!==void 0&&(n.retroreflectivity=this.retroreflectivity),this.iridescence!==void 0&&(n.iridescence=this.iridescence),this.iridescenceIOR!==void 0&&(n.iridescenceIOR=this.iridescenceIOR),this.iridescenceThicknessMinimum!==void 0&&(n.iridescenceThicknessMinimum=this.iridescenceThicknessMinimum),this.iridescenceThicknessMaximum!==void 0&&(n.iridescenceThicknessMaximum=this.iridescenceThicknessMaximum),this.iridescenceMap&&this.iridescenceMap.isTexture&&(n.iridescenceMap=this.iridescenceMap.toJSON(e).uuid),this.iridescenceThicknessMap&&this.iridescenceThicknessMap.isTexture&&(n.iridescenceThicknessMap=this.iridescenceThicknessMap.toJSON(e).uuid),this.anisotropy!==void 0&&(n.anisotropy=this.anisotropy),this.anisotropyRotation!==void 0&&(n.anisotropyRotation=this.anisotropyRotation),this.anisotropyMap&&this.anisotropyMap.isTexture&&(n.anisotropyMap=this.anisotropyMap.toJSON(e).uuid),this.map&&this.map.isTexture&&(n.map=this.map.toJSON(e).uuid),this.matcap&&this.matcap.isTexture&&(n.matcap=this.matcap.toJSON(e).uuid),this.alphaMap&&this.alphaMap.isTexture&&(n.alphaMap=this.alphaMap.toJSON(e).uuid),this.lightMap&&this.lightMap.isTexture&&(n.lightMap=this.lightMap.toJSON(e).uuid,n.lightMapIntensity=this.lightMapIntensity),this.aoMap&&this.aoMap.isTexture&&(n.aoMap=this.aoMap.toJSON(e).uuid,n.aoMapIntensity=this.aoMapIntensity),this.bumpMap&&this.bumpMap.isTexture&&(n.bumpMap=this.bumpMap.toJSON(e).uuid,n.bumpScale=this.bumpScale),this.normalMap&&this.normalMap.isTexture&&(n.normalMap=this.normalMap.toJSON(e).uuid,n.normalMapType=this.normalMapType,n.normalScale=this.normalScale.toArray()),this.displacementMap&&this.displacementMap.isTexture&&(n.displacementMap=this.displacementMap.toJSON(e).uuid,n.displacementScale=this.displacementScale,n.displacementBias=this.displacementBias),this.roughnessMap&&this.roughnessMap.isTexture&&(n.roughnessMap=this.roughnessMap.toJSON(e).uuid),this.metalnessMap&&this.metalnessMap.isTexture&&(n.metalnessMap=this.metalnessMap.toJSON(e).uuid),this.emissiveMap&&this.emissiveMap.isTexture&&(n.emissiveMap=this.emissiveMap.toJSON(e).uuid),this.specularMap&&this.specularMap.isTexture&&(n.specularMap=this.specularMap.toJSON(e).uuid),this.specularIntensityMap&&this.specularIntensityMap.isTexture&&(n.specularIntensityMap=this.specularIntensityMap.toJSON(e).uuid),this.specularColorMap&&this.specularColorMap.isTexture&&(n.specularColorMap=this.specularColorMap.toJSON(e).uuid),this.envMap&&this.envMap.isTexture&&(n.envMap=this.envMap.toJSON(e).uuid,this.combine!==void 0&&(n.combine=this.combine)),this.envMapRotation!==void 0&&(n.envMapRotation=this.envMapRotation.toArray()),this.envMapIntensity!==void 0&&(n.envMapIntensity=this.envMapIntensity),this.reflectivity!==void 0&&(n.reflectivity=this.reflectivity),this.refractionRatio!==void 0&&(n.refractionRatio=this.refractionRatio),this.gradientMap&&this.gradientMap.isTexture&&(n.gradientMap=this.gradientMap.toJSON(e).uuid),this.transmission!==void 0&&(n.transmission=this.transmission),this.transmissionMap&&this.transmissionMap.isTexture&&(n.transmissionMap=this.transmissionMap.toJSON(e).uuid),this.thickness!==void 0&&(n.thickness=this.thickness),this.thicknessMap&&this.thicknessMap.isTexture&&(n.thicknessMap=this.thicknessMap.toJSON(e).uuid),this.attenuationDistance!==void 0&&(n.attenuationDistance=this.attenuationDistance),this.attenuationColor!==void 0&&(n.attenuationColor=this.attenuationColor.getHex()),this.size!==void 0&&(n.size=this.size),this.sizeAttenuation!==void 0&&(n.sizeAttenuation=this.sizeAttenuation),Array.isArray(this.clippingPlanes)&&this.clippingPlanes.length>0&&(n.clippingPlanes=this.clippingPlanes.map(e=>e.toJSON())),this.rotation!==void 0&&(n.rotation=this.rotation),this.depthPacking!==void 0&&(n.depthPacking=this.depthPacking),this.linewidth!==void 0&&(n.linewidth=this.linewidth),this.linecap!==void 0&&(n.linecap=this.linecap),this.linejoin!==void 0&&(n.linejoin=this.linejoin),this.dashSize!==void 0&&(n.dashSize=this.dashSize),this.gapSize!==void 0&&(n.gapSize=this.gapSize),this.scale!==void 0&&(n.scale=this.scale),this.wireframe!==void 0&&(n.wireframe=this.wireframe),this.wireframeLinewidth!==void 0&&(n.wireframeLinewidth=this.wireframeLinewidth),this.wireframeLinecap!==void 0&&(n.wireframeLinecap=this.wireframeLinecap),this.wireframeLinejoin!==void 0&&(n.wireframeLinejoin=this.wireframeLinejoin),this.flatShading!==void 0&&(n.flatShading=this.flatShading),this.fog!==void 0&&(n.fog=this.fog),Object.keys(this.userData).length>0&&(n.userData=this.userData);function r(e){let t=[];for(let n in e){let r=e[n];delete r.metadata,t.push(r)}return t}if(t){let t=r(e.textures),i=r(e.images);t.length>0&&(n.textures=t),i.length>0&&(n.images=i)}return n}fromJSON(e,t){if(e.uuid!==void 0&&(this.uuid=e.uuid),e.name!==void 0&&(this.name=e.name),e.color!==void 0&&this.color!==void 0&&this.color.setHex(e.color),e.roughness!==void 0&&(this.roughness=e.roughness),e.metalness!==void 0&&(this.metalness=e.metalness),e.sheen!==void 0&&(this.sheen=e.sheen),e.sheenColor!==void 0&&(this.sheenColor=new U().setHex(e.sheenColor)),e.sheenRoughness!==void 0&&(this.sheenRoughness=e.sheenRoughness),e.emissive!==void 0&&this.emissive!==void 0&&this.emissive.setHex(e.emissive),e.specular!==void 0&&this.specular!==void 0&&this.specular.setHex(e.specular),e.specularIntensity!==void 0&&(this.specularIntensity=e.specularIntensity),e.specularColor!==void 0&&this.specularColor!==void 0&&this.specularColor.setHex(e.specularColor),e.shininess!==void 0&&(this.shininess=e.shininess),e.clearcoat!==void 0&&(this.clearcoat=e.clearcoat),e.clearcoatRoughness!==void 0&&(this.clearcoatRoughness=e.clearcoatRoughness),e.diffuseRoughness!==void 0&&(this.diffuseRoughness=e.diffuseRoughness),e.dispersion!==void 0&&(this.dispersion=e.dispersion),e.retroreflectivity!==void 0&&(this.retroreflectivity=e.retroreflectivity),e.iridescence!==void 0&&(this.iridescence=e.iridescence),e.iridescenceIOR!==void 0&&(this.iridescenceIOR=e.iridescenceIOR),e.iridescenceThicknessMinimum!==void 0&&(this.iridescenceThicknessMinimum=e.iridescenceThicknessMinimum),e.iridescenceThicknessMaximum!==void 0&&(this.iridescenceThicknessMaximum=e.iridescenceThicknessMaximum),e.iridescenceThicknessRange!==void 0&&(this.iridescenceThicknessMinimum=e.iridescenceThicknessRange[0],this.iridescenceThicknessMaximum=e.iridescenceThicknessRange[1]),e.transmission!==void 0&&(this.transmission=e.transmission),e.thickness!==void 0&&(this.thickness=e.thickness),e.attenuationDistance!==void 0&&(this.attenuationDistance=e.attenuationDistance),e.attenuationColor!==void 0&&this.attenuationColor!==void 0&&this.attenuationColor.setHex(e.attenuationColor),e.anisotropy!==void 0&&(this.anisotropy=e.anisotropy),e.anisotropyRotation!==void 0&&(this.anisotropyRotation=e.anisotropyRotation),e.fog!==void 0&&(this.fog=e.fog),e.flatShading!==void 0&&(this.flatShading=e.flatShading),e.blending!==void 0&&(this.blending=e.blending),e.combine!==void 0&&(this.combine=e.combine),e.side!==void 0&&(this.side=e.side),e.shadowSide!==void 0&&(this.shadowSide=e.shadowSide),e.opacity!==void 0&&(this.opacity=e.opacity),e.transparent!==void 0&&(this.transparent=e.transparent),e.alphaTest!==void 0&&(this.alphaTest=e.alphaTest),e.alphaHash!==void 0&&(this.alphaHash=e.alphaHash),e.depthFunc!==void 0&&(this.depthFunc=e.depthFunc),e.depthTest!==void 0&&(this.depthTest=e.depthTest),e.depthWrite!==void 0&&(this.depthWrite=e.depthWrite),e.colorWrite!==void 0&&(this.colorWrite=e.colorWrite),e.clippingPlanes!==void 0&&(this.clippingPlanes=e.clippingPlanes.map(e=>new Vr().fromJSON(e))),e.clipIntersection!==void 0&&(this.clipIntersection=e.clipIntersection),e.clipShadows!==void 0&&(this.clipShadows=e.clipShadows),e.depthPacking!==void 0&&(this.depthPacking=e.depthPacking),e.blendSrc!==void 0&&(this.blendSrc=e.blendSrc),e.blendDst!==void 0&&(this.blendDst=e.blendDst),e.blendEquation!==void 0&&(this.blendEquation=e.blendEquation),e.blendSrcAlpha!==void 0&&(this.blendSrcAlpha=e.blendSrcAlpha),e.blendDstAlpha!==void 0&&(this.blendDstAlpha=e.blendDstAlpha),e.blendEquationAlpha!==void 0&&(this.blendEquationAlpha=e.blendEquationAlpha),e.blendColor!==void 0&&this.blendColor!==void 0&&this.blendColor.setHex(e.blendColor),e.blendAlpha!==void 0&&(this.blendAlpha=e.blendAlpha),e.stencilWriteMask!==void 0&&(this.stencilWriteMask=e.stencilWriteMask),e.stencilFunc!==void 0&&(this.stencilFunc=e.stencilFunc),e.stencilRef!==void 0&&(this.stencilRef=e.stencilRef),e.stencilFuncMask!==void 0&&(this.stencilFuncMask=e.stencilFuncMask),e.stencilFail!==void 0&&(this.stencilFail=e.stencilFail),e.stencilZFail!==void 0&&(this.stencilZFail=e.stencilZFail),e.stencilZPass!==void 0&&(this.stencilZPass=e.stencilZPass),e.stencilWrite!==void 0&&(this.stencilWrite=e.stencilWrite),e.wireframe!==void 0&&(this.wireframe=e.wireframe),e.wireframeLinewidth!==void 0&&(this.wireframeLinewidth=e.wireframeLinewidth),e.wireframeLinecap!==void 0&&(this.wireframeLinecap=e.wireframeLinecap),e.wireframeLinejoin!==void 0&&(this.wireframeLinejoin=e.wireframeLinejoin),e.rotation!==void 0&&(this.rotation=e.rotation),e.linewidth!==void 0&&(this.linewidth=e.linewidth),e.linecap!==void 0&&(this.linecap=e.linecap),e.linejoin!==void 0&&(this.linejoin=e.linejoin),e.dashSize!==void 0&&(this.dashSize=e.dashSize),e.gapSize!==void 0&&(this.gapSize=e.gapSize),e.scale!==void 0&&(this.scale=e.scale),e.polygonOffset!==void 0&&(this.polygonOffset=e.polygonOffset),e.polygonOffsetFactor!==void 0&&(this.polygonOffsetFactor=e.polygonOffsetFactor),e.polygonOffsetUnits!==void 0&&(this.polygonOffsetUnits=e.polygonOffsetUnits),e.dithering!==void 0&&(this.dithering=e.dithering),e.alphaToCoverage!==void 0&&(this.alphaToCoverage=e.alphaToCoverage),e.premultipliedAlpha!==void 0&&(this.premultipliedAlpha=e.premultipliedAlpha),e.forceSinglePass!==void 0&&(this.forceSinglePass=e.forceSinglePass),e.allowOverride!==void 0&&(this.allowOverride=e.allowOverride),e.visible!==void 0&&(this.visible=e.visible),e.toneMapped!==void 0&&(this.toneMapped=e.toneMapped),e.userData!==void 0&&(this.userData=e.userData),e.vertexColors!==void 0&&(this.vertexColors=typeof e.vertexColors==`number`?e.vertexColors>0:e.vertexColors),e.size!==void 0&&(this.size=e.size),e.sizeAttenuation!==void 0&&(this.sizeAttenuation=e.sizeAttenuation),e.map!==void 0&&(this.map=t[e.map]||null),e.matcap!==void 0&&(this.matcap=t[e.matcap]||null),e.alphaMap!==void 0&&(this.alphaMap=t[e.alphaMap]||null),e.bumpMap!==void 0&&(this.bumpMap=t[e.bumpMap]||null),e.bumpScale!==void 0&&(this.bumpScale=e.bumpScale),e.normalMap!==void 0&&(this.normalMap=t[e.normalMap]||null),e.normalMapType!==void 0&&(this.normalMapType=e.normalMapType),e.normalScale!==void 0){let t=e.normalScale;Array.isArray(t)===!1&&(t=[t,t]),this.normalScale=new B().fromArray(t)}return e.displacementMap!==void 0&&(this.displacementMap=t[e.displacementMap]||null),e.displacementScale!==void 0&&(this.displacementScale=e.displacementScale),e.displacementBias!==void 0&&(this.displacementBias=e.displacementBias),e.roughnessMap!==void 0&&(this.roughnessMap=t[e.roughnessMap]||null),e.metalnessMap!==void 0&&(this.metalnessMap=t[e.metalnessMap]||null),e.emissiveMap!==void 0&&(this.emissiveMap=t[e.emissiveMap]||null),e.emissiveIntensity!==void 0&&(this.emissiveIntensity=e.emissiveIntensity),e.specularMap!==void 0&&(this.specularMap=t[e.specularMap]||null),e.specularIntensityMap!==void 0&&(this.specularIntensityMap=t[e.specularIntensityMap]||null),e.specularColorMap!==void 0&&(this.specularColorMap=t[e.specularColorMap]||null),e.envMap!==void 0&&(this.envMap=t[e.envMap]||null),e.envMapRotation!==void 0&&this.envMapRotation.fromArray(e.envMapRotation),e.envMapIntensity!==void 0&&(this.envMapIntensity=e.envMapIntensity),e.reflectivity!==void 0&&(this.reflectivity=e.reflectivity),e.refractionRatio!==void 0&&(this.refractionRatio=e.refractionRatio),e.lightMap!==void 0&&(this.lightMap=t[e.lightMap]||null),e.lightMapIntensity!==void 0&&(this.lightMapIntensity=e.lightMapIntensity),e.aoMap!==void 0&&(this.aoMap=t[e.aoMap]||null),e.aoMapIntensity!==void 0&&(this.aoMapIntensity=e.aoMapIntensity),e.gradientMap!==void 0&&(this.gradientMap=t[e.gradientMap]||null),e.clearcoatMap!==void 0&&(this.clearcoatMap=t[e.clearcoatMap]||null),e.clearcoatRoughnessMap!==void 0&&(this.clearcoatRoughnessMap=t[e.clearcoatRoughnessMap]||null),e.clearcoatNormalMap!==void 0&&(this.clearcoatNormalMap=t[e.clearcoatNormalMap]||null),e.clearcoatNormalScale!==void 0&&(this.clearcoatNormalScale=new B().fromArray(e.clearcoatNormalScale)),e.diffuseRoughnessMap!==void 0&&(this.diffuseRoughnessMap=t[e.diffuseRoughnessMap]||null),e.iridescenceMap!==void 0&&(this.iridescenceMap=t[e.iridescenceMap]||null),e.iridescenceThicknessMap!==void 0&&(this.iridescenceThicknessMap=t[e.iridescenceThicknessMap]||null),e.transmissionMap!==void 0&&(this.transmissionMap=t[e.transmissionMap]||null),e.thicknessMap!==void 0&&(this.thicknessMap=t[e.thicknessMap]||null),e.anisotropyMap!==void 0&&(this.anisotropyMap=t[e.anisotropyMap]||null),e.sheenColorMap!==void 0&&(this.sheenColorMap=t[e.sheenColorMap]||null),e.sheenRoughnessMap!==void 0&&(this.sheenRoughnessMap=t[e.sheenRoughnessMap]||null),this}clone(){return new this.constructor().copy(this)}copy(e){this.name=e.name,this.blending=e.blending,this.side=e.side,this.vertexColors=e.vertexColors,this.opacity=e.opacity,this.transparent=e.transparent,this.blendSrc=e.blendSrc,this.blendDst=e.blendDst,this.blendEquation=e.blendEquation,this.blendSrcAlpha=e.blendSrcAlpha,this.blendDstAlpha=e.blendDstAlpha,this.blendEquationAlpha=e.blendEquationAlpha,this.blendColor.copy(e.blendColor),this.blendAlpha=e.blendAlpha,this.depthFunc=e.depthFunc,this.depthTest=e.depthTest,this.depthWrite=e.depthWrite,this.stencilWriteMask=e.stencilWriteMask,this.stencilFunc=e.stencilFunc,this.stencilRef=e.stencilRef,this.stencilFuncMask=e.stencilFuncMask,this.stencilFail=e.stencilFail,this.stencilZFail=e.stencilZFail,this.stencilZPass=e.stencilZPass,this.stencilWrite=e.stencilWrite;let t=e.clippingPlanes,n=null;if(t!==null){let e=t.length;n=Array(e);for(let r=0;r!==e;++r)n[r]=t[r].clone()}return this.clippingPlanes=n,this.clipIntersection=e.clipIntersection,this.clipShadows=e.clipShadows,this.shadowSide=e.shadowSide,this.colorWrite=e.colorWrite,this.precision=e.precision,this.polygonOffset=e.polygonOffset,this.polygonOffsetFactor=e.polygonOffsetFactor,this.polygonOffsetUnits=e.polygonOffsetUnits,this.dithering=e.dithering,this.alphaTest=e.alphaTest,this.alphaHash=e.alphaHash,this.alphaToCoverage=e.alphaToCoverage,this.premultipliedAlpha=e.premultipliedAlpha,this.forceSinglePass=e.forceSinglePass,this.allowOverride=e.allowOverride,this.visible=e.visible,this.toneMapped=e.toneMapped,this.userData=JSON.parse(JSON.stringify(e.userData)),this}dispose(){this.dispatchEvent({type:`dispose`})}set needsUpdate(e){e===!0&&this.version++}},Wr=class extends Ur{constructor(e){super(),this.isSpriteMaterial=!0,this.type=`SpriteMaterial`,this.color=new U(0xffffff),this.map=null,this.alphaMap=null,this.rotation=0,this.sizeAttenuation=!0,this.transparent=!0,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.alphaMap=e.alphaMap,this.rotation=e.rotation,this.sizeAttenuation=e.sizeAttenuation,this.fog=e.fog,this}},Gr,Kr=new V,qr=new V,Jr=new V,Yr=new B,Xr=new B,Zr=new nn,Qr=new V,$r=new V,ei=new V,ti=new B,ni=new B,ri=new B,ii=class extends An{constructor(e=new Wr){if(super(),this.isSprite=!0,this.type=`Sprite`,Gr===void 0){Gr=new Nr;let e=new Pr(new Float32Array([-.5,-.5,0,0,0,.5,-.5,0,1,0,.5,.5,0,1,1,-.5,.5,0,0,1]),5);Gr.setIndex([0,1,2,0,2,3]),Gr.setAttribute(`position`,new Lr(e,3,0,!1)),Gr.setAttribute(`uv`,new Lr(e,2,3,!1))}this.geometry=Gr,this.material=e,this.center=new B(.5,.5),this.count=1}intersectsFrustum(e){return e.intersectsSprite(this)}raycast(e,t){e.camera===null&&R(`Sprite: "Raycaster.camera" needs to be set in order to raycast against sprites.`),qr.setFromMatrixScale(this.matrixWorld),Zr.copy(e.camera.matrixWorld),this.modelViewMatrix.multiplyMatrices(e.camera.matrixWorldInverse,this.matrixWorld),Jr.setFromMatrixPosition(this.modelViewMatrix),e.camera.isPerspectiveCamera&&this.material.sizeAttenuation===!1&&qr.multiplyScalar(-Jr.z);let n=this.material.rotation,r,i;n!==0&&(i=Math.cos(n),r=Math.sin(n));let a=this.center;ai(Qr.set(-.5,-.5,0),Jr,a,qr,r,i),ai($r.set(.5,-.5,0),Jr,a,qr,r,i),ai(ei.set(.5,.5,0),Jr,a,qr,r,i),ti.set(0,0),ni.set(1,0),ri.set(1,1);let o=e.ray.intersectTriangle(Qr,$r,ei,!1,Kr);if(o===null&&(ai($r.set(-.5,.5,0),Jr,a,qr,r,i),ni.set(0,1),o=e.ray.intersectTriangle(Qr,ei,$r,!1,Kr),o===null))return;let s=e.ray.origin.distanceTo(Kr);s<e.near||s>e.far||t.push({distance:s,point:Kr.clone(),uv:$n.getInterpolation(Kr,Qr,$r,ei,ti,ni,ri,new B),face:null,object:this})}copy(e,t){return super.copy(e,t),e.center!==void 0&&this.center.copy(e.center),this.material=e.material,this}toJSON(e){let t=super.toJSON(e);return t.object.center=this.center.toArray(),t}};function ai(e,t,n,r,i,a){Yr.subVectors(e,n).addScalar(.5).multiply(r),i===void 0?Xr.copy(Yr):(Xr.x=a*Yr.x-i*Yr.y,Xr.y=i*Yr.x+a*Yr.y),e.copy(t),e.x+=Xr.x,e.y+=Xr.y,e.applyMatrix4(Zr)}var oi=new V,si=new V,ci=new V,li=new V,ui=class{constructor(e=new V,t=new V(0,0,-1)){this.origin=e,this.direction=t}set(e,t){return this.origin.copy(e),this.direction.copy(t),this}copy(e){return this.origin.copy(e.origin),this.direction.copy(e.direction),this}at(e,t){return t.copy(this.origin).addScaledVector(this.direction,e)}lookAt(e){return this.direction.copy(e).sub(this.origin).normalize(),this}recast(e){return this.origin.copy(this.at(e,oi)),this}closestPointToPoint(e,t){t.subVectors(e,this.origin);let n=t.dot(this.direction);return n<0?t.copy(this.origin):t.copy(this.origin).addScaledVector(this.direction,n)}distanceToPoint(e){return Math.sqrt(this.distanceSqToPoint(e))}distanceSqToPoint(e){let t=oi.subVectors(e,this.origin).dot(this.direction);return t<0?this.origin.distanceToSquared(e):(oi.copy(this.origin).addScaledVector(this.direction,t),oi.distanceToSquared(e))}distanceSqToSegment(e,t,n,r){si.copy(e).add(t).multiplyScalar(.5),ci.copy(t).sub(e).normalize(),li.copy(this.origin).sub(si);let i=e.distanceTo(t)*.5,a=-this.direction.dot(ci),o=li.dot(this.direction),s=-li.dot(ci),c=li.lengthSq(),l=Math.abs(1-a*a),u,d,f,p;if(l>0){if(u=a*s-o,d=a*o-s,p=i*l,u>=0){if(d>=-p){if(d<=p){let e=1/l;u*=e,d*=e,f=u*(u+a*d+2*o)+d*(a*u+d+2*s)+c}else d=i,u=Math.max(0,-(a*d+o)),f=-u*u+d*(d+2*s)+c}else d=-i,u=Math.max(0,-(a*d+o)),f=-u*u+d*(d+2*s)+c}else d<=-p?(u=Math.max(0,-(-a*i+o)),d=u>0?-i:Math.min(Math.max(-i,-s),i),f=-u*u+d*(d+2*s)+c):d<=p?(u=0,d=Math.min(Math.max(-i,-s),i),f=d*(d+2*s)+c):(u=Math.max(0,-(a*i+o)),d=u>0?i:Math.min(Math.max(-i,-s),i),f=-u*u+d*(d+2*s)+c)}else d=a>0?-i:i,u=Math.max(0,-(a*d+o)),f=-u*u+d*(d+2*s)+c;return n&&n.copy(this.origin).addScaledVector(this.direction,u),r&&r.copy(si).addScaledVector(ci,d),f}intersectSphere(e,t){if(e.radius<0)return null;oi.subVectors(e.center,this.origin);let n=oi.dot(this.direction),r=oi.dot(oi)-n*n,i=e.radius*e.radius;if(r>i)return null;let a=Math.sqrt(i-r),o=n-a,s=n+a;return s<0?null:o<0?this.at(s,t):this.at(o,t)}intersectsSphere(e){return e.radius<0?!1:this.distanceSqToPoint(e.center)<=e.radius*e.radius}distanceToPlane(e){let t=e.normal.dot(this.direction);if(t===0)return e.distanceToPoint(this.origin)===0?0:null;let n=-(this.origin.dot(e.normal)+e.constant)/t;return n>=0?n:null}intersectPlane(e,t){let n=this.distanceToPlane(e);return n===null?null:this.at(n,t)}intersectsPlane(e){let t=e.distanceToPoint(this.origin);return t===0||e.normal.dot(this.direction)*t<0}intersectBox(e,t){let n,r,i,a,o,s,c=1/this.direction.x,l=1/this.direction.y,u=1/this.direction.z,d=this.origin;return c>=0?(n=(e.min.x-d.x)*c,r=(e.max.x-d.x)*c):(n=(e.max.x-d.x)*c,r=(e.min.x-d.x)*c),l>=0?(i=(e.min.y-d.y)*l,a=(e.max.y-d.y)*l):(i=(e.max.y-d.y)*l,a=(e.min.y-d.y)*l),n>a||i>r||((i>n||isNaN(n))&&(n=i),(a<r||isNaN(r))&&(r=a),u>=0?(o=(e.min.z-d.z)*u,s=(e.max.z-d.z)*u):(o=(e.max.z-d.z)*u,s=(e.min.z-d.z)*u),n>s||o>r)||((o>n||n!==n)&&(n=o),(s<r||r!==r)&&(r=s),r<0)?null:this.at(n>=0?n:r,t)}intersectsBox(e){return this.intersectBox(e,oi)!==null}intersectTriangle(e,t,n,r,i){let a=this.origin,o=this.direction,s=o.x,c=o.y,l=o.z,u=e.x-a.x,d=e.y-a.y,f=e.z-a.z,p=t.x-a.x,m=t.y-a.y,h=t.z-a.z,g=n.x-a.x,_=n.y-a.y,v=n.z-a.z,y=Math.abs(s),b=Math.abs(c),x=Math.abs(l),S,C,w,T,E,D,O,k,A,ee,te,ne;if(y>=b&&y>=x?(w=s,D=u,A=p,ne=g,s>=0?(S=c,C=l,T=d,E=f,O=m,k=h,ee=_,te=v):(S=l,C=c,T=f,E=d,O=h,k=m,ee=v,te=_)):b>=x?(w=c,D=d,A=m,ne=_,c>=0?(S=l,C=s,T=f,E=u,O=h,k=p,ee=v,te=g):(S=s,C=l,T=u,E=f,O=p,k=h,ee=g,te=v)):(w=l,D=f,A=h,ne=v,l>=0?(S=s,C=c,T=u,E=d,O=p,k=m,ee=g,te=_):(S=c,C=s,T=d,E=u,O=m,k=p,ee=_,te=g)),w===0)return null;let j=S/w,re=C/w,M=1/w,ie=T-j*D,ae=E-re*D,oe=O-j*A,se=k-re*A,ce=ee-j*ne,le=te-re*ne,ue=ce*se-le*oe,N=ie*le-ae*ce,de=oe*ae-se*ie;if(r){if(ue<0||N<0||de<0)return null}else if((ue<0||N<0||de<0)&&(ue>0||N>0||de>0))return null;let fe=ue+N+de;if(fe===0)return null;let pe=M*(ue*D+N*A+de*ne);return(fe>0?pe<0:pe>0)?null:this.at(pe/fe,i)}applyMatrix4(e){return this.origin.applyMatrix4(e),this.direction.transformDirection(e),this}equals(e){return e.origin.equals(this.origin)&&e.direction.equals(this.direction)}clone(){return new this.constructor().copy(this)}},di=class extends Ur{constructor(e){super(),this.isMeshBasicMaterial=!0,this.type=`MeshBasicMaterial`,this.color=new U(0xffffff),this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new pn,this.combine=0,this.reflectivity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap=`round`,this.wireframeLinejoin=`round`,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.specularMap=e.specularMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.combine=e.combine,this.reflectivity=e.reflectivity,this.refractionRatio=e.refractionRatio,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.fog=e.fog,this}},fi=new nn,pi=new ui,mi=new Tr,hi=new V,gi=new V,_i=new V,vi=new V,yi=new V,bi=new V,xi=new V,Si=new V,Ci=class extends An{constructor(e=new Nr,t=new di){super(),this.isMesh=!0,this.type=`Mesh`,this.geometry=e,this.material=t,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.count=1,this.updateMorphTargets()}copy(e,t){return super.copy(e,t),this.morphTargetInfluences=e.morphTargetInfluences===void 0?void 0:e.morphTargetInfluences.slice(),this.morphTargetDictionary=e.morphTargetDictionary===void 0?void 0:Object.assign({},e.morphTargetDictionary),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}updateMorphTargets(){let e=this.geometry.morphAttributes,t=Object.keys(e);if(t.length>0){let n=e[t[0]];if(n!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let e=0,t=n.length;e<t;e++){let t=n[e].name||String(e);this.morphTargetInfluences.push(0),this.morphTargetDictionary[t]=e}}}}getVertexPosition(e,t){let n=this.geometry,r=n.attributes.position,i=n.morphAttributes.position,a=n.morphTargetsRelative;t.fromBufferAttribute(r,e);let o=this.morphTargetInfluences;if(i&&o){bi.set(0,0,0);for(let n=0,r=i.length;n<r;n++){let r=o[n],s=i[n];r!==0&&(yi.fromBufferAttribute(s,e),a?bi.addScaledVector(yi,r):bi.addScaledVector(yi.sub(t),r))}t.add(bi)}return t}intersectsFrustum(e){return e.intersectsObject(this)}raycast(e,t){let n=this.geometry,r=this.material,i=this.matrixWorld;r!==void 0&&(n.boundingSphere===null&&n.computeBoundingSphere(),mi.copy(n.boundingSphere),mi.applyMatrix4(i),pi.copy(e.ray).recast(e.near),mi.containsPoint(pi.origin)===!1&&(pi.intersectSphere(mi,hi)===null||pi.origin.distanceToSquared(hi)>(e.far-e.near)**2)||(fi.copy(i).invert(),pi.copy(e.ray).applyMatrix4(fi),(n.boundingBox===null||pi.intersectsBox(n.boundingBox)!==!1)&&this._computeIntersections(e,t,pi)))}_computeIntersections(e,t,n){let r,i=this.geometry,a=this.material,o=i.index,s=i.attributes.position,c=i.attributes.uv,l=i.attributes.uv1,u=i.attributes.normal,d=i.groups,f=i.drawRange;if(o!==null){if(Array.isArray(a))for(let i=0,s=d.length;i<s;i++){let s=d[i],p=a[s.materialIndex],m=Math.max(s.start,f.start),h=Math.min(o.count,Math.min(s.start+s.count,f.start+f.count));for(let i=m,a=h;i<a;i+=3){let a=o.getX(i),d=o.getX(i+1),f=o.getX(i+2);r=Ti(this,p,e,n,c,l,u,a,d,f),r&&(r.faceIndex=Math.floor(i/3),r.face.materialIndex=s.materialIndex,t.push(r))}}else{let i=Math.max(0,f.start),s=Math.min(o.count,f.start+f.count);for(let d=i,f=s;d<f;d+=3){let i=o.getX(d),s=o.getX(d+1),f=o.getX(d+2);r=Ti(this,a,e,n,c,l,u,i,s,f),r&&(r.faceIndex=Math.floor(d/3),t.push(r))}}}else if(s!==void 0){if(Array.isArray(a))for(let i=0,o=d.length;i<o;i++){let o=d[i],p=a[o.materialIndex],m=Math.max(o.start,f.start),h=Math.min(s.count,Math.min(o.start+o.count,f.start+f.count));for(let i=m,a=h;i<a;i+=3){let a=i,s=i+1,d=i+2;r=Ti(this,p,e,n,c,l,u,a,s,d),r&&(r.faceIndex=Math.floor(i/3),r.face.materialIndex=o.materialIndex,t.push(r))}}else{let i=Math.max(0,f.start),o=Math.min(s.count,f.start+f.count);for(let s=i,d=o;s<d;s+=3){let i=s,o=s+1,d=s+2;r=Ti(this,a,e,n,c,l,u,i,o,d),r&&(r.faceIndex=Math.floor(s/3),t.push(r))}}}}};function wi(e,t,n,r,i,a,o,s){let c;if(c=t.side===1?r.intersectTriangle(o,a,i,!0,s):r.intersectTriangle(i,a,o,t.side===0,s),c===null)return null;Si.copy(s),Si.applyMatrix4(e.matrixWorld);let l=n.ray.origin.distanceTo(Si);return l<n.near||l>n.far?null:{distance:l,point:Si.clone(),object:e}}function Ti(e,t,n,r,i,a,o,s,c,l){e.getVertexPosition(s,gi),e.getVertexPosition(c,_i),e.getVertexPosition(l,vi);let u=wi(e,t,n,r,gi,_i,vi,xi);if(u){let e=new V;$n.getBarycoord(xi,gi,_i,vi,e),i&&(u.uv=$n.getInterpolatedAttribute(i,s,c,l,e,new B)),a&&(u.uv1=$n.getInterpolatedAttribute(a,s,c,l,e,new B)),o&&(u.normal=$n.getInterpolatedAttribute(o,s,c,l,e,new V),u.normal.dot(r.direction)>0&&u.normal.multiplyScalar(-1));let t={a:s,b:c,c:l,normal:new V,materialIndex:0};$n.getNormal(gi,_i,vi,t.normal),u.face=t,u.barycoord=e}return u}var Ei=class extends Xt{constructor(e=null,t=1,n=1,r,i,o,s,c,l=a,u=a,d,f){super(null,o,s,c,l,u,r,i,d,f),this.isDataTexture=!0,this.image={data:e,width:t,height:n},this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}},Di=new Tr,Oi=new B(.5,.5),ki=new V,Ai=class{constructor(e=new Vr,t=new Vr,n=new Vr,r=new Vr,i=new Vr,a=new Vr){this.planes=[e,t,n,r,i,a]}set(e,t,n,r,i,a){let o=this.planes;return o[0].copy(e),o[1].copy(t),o[2].copy(n),o[3].copy(r),o[4].copy(i),o[5].copy(a),this}copy(e){let t=this.planes;for(let n=0;n<6;n++)t[n].copy(e.planes[n]);return this}setFromProjectionMatrix(e,t=Je,n=!1){let r=this.planes,i=e.elements,a=i[0],o=i[1],s=i[2],c=i[3],l=i[4],u=i[5],d=i[6],f=i[7],p=i[8],m=i[9],h=i[10],g=i[11],_=i[12],v=i[13],y=i[14],b=i[15];if(r[0].setComponents(c-a,f-l,g-p,b-_).normalize(),r[1].setComponents(c+a,f+l,g+p,b+_).normalize(),r[2].setComponents(c+o,f+u,g+m,b+v).normalize(),r[3].setComponents(c-o,f-u,g-m,b-v).normalize(),n)r[4].setComponents(s,d,h,y).normalize(),r[5].setComponents(c-s,f-d,g-h,b-y).normalize();else if(r[4].setComponents(c-s,f-d,g-h,b-y).normalize(),t===2e3)r[5].setComponents(c+s,f+d,g+h,b+y).normalize();else if(t===2001)r[5].setComponents(s,d,h,y).normalize();else throw Error(`THREE.Frustum.setFromProjectionMatrix(): Invalid coordinate system: `+t);return this}intersectsObject(e){if(e.boundingSphere!==void 0)e.boundingSphere===null&&e.computeBoundingSphere(),Di.copy(e.boundingSphere).applyMatrix4(e.matrixWorld);else{let t=e.geometry;t.boundingSphere===null&&t.computeBoundingSphere(),Di.copy(t.boundingSphere).applyMatrix4(e.matrixWorld)}return this.intersectsSphere(Di)}intersectsSprite(e){return Di.center.set(0,0,0),Di.radius=.7071067811865476+Oi.distanceTo(e.center),Di.applyMatrix4(e.matrixWorld),this.intersectsSphere(Di)}intersectsSphere(e){let t=this.planes,n=e.center,r=-e.radius;for(let e=0;e<6;e++)if(t[e].distanceToPoint(n)<r)return!1;return!0}intersectsBox(e){let t=this.planes;for(let n=0;n<6;n++){let r=t[n];if(ki.x=r.normal.x>0?e.max.x:e.min.x,ki.y=r.normal.y>0?e.max.y:e.min.y,ki.z=r.normal.z>0?e.max.z:e.min.z,r.distanceToPoint(ki)<0)return!1}return!0}containsPoint(e){let t=this.planes;for(let n=0;n<6;n++)if(t[n].distanceToPoint(e)<0)return!1;return!0}clone(){return new this.constructor().copy(this)}},ji=new nn,Mi=class e{constructor(){this.coordinateSystem=Je,this._frustums=[],this._count=0}setFromArrayCamera(e){let t=e.cameras,n=this._frustums;for(let e=0;e<t.length;e++){let r=t[e];ji.multiplyMatrices(r.projectionMatrix,r.matrixWorldInverse),n[e]===void 0&&(n[e]=new Ai),n[e].setFromProjectionMatrix(ji,r.coordinateSystem,r.reversedDepth)}return this._count=t.length,this}getFrustum(e){return this._frustums[e]}intersectsObject(e){let t=this._frustums;for(let n=0;n<this._count;n++)if(t[n].intersectsObject(e))return!0;return!1}intersectsSprite(e){let t=this._frustums;for(let n=0;n<this._count;n++)if(t[n].intersectsSprite(e))return!0;return!1}intersectsSphere(e){let t=this._frustums;for(let n=0;n<this._count;n++)if(t[n].intersectsSphere(e))return!0;return!1}intersectsBox(e){let t=this._frustums;for(let n=0;n<this._count;n++)if(t[n].intersectsBox(e))return!0;return!1}containsPoint(e){let t=this._frustums;for(let n=0;n<this._count;n++)if(t[n].containsPoint(e))return!0;return!1}copy(e){this.coordinateSystem=e.coordinateSystem;let t=this._frustums,n=e._frustums;for(let r=0;r<e._count;r++)t[r]===void 0&&(t[r]=new Ai),t[r].copy(n[r]);return this._count=e._count,this}clone(){return new e().copy(this)}},Ni=class extends Ur{constructor(e){super(),this.isLineBasicMaterial=!0,this.type=`LineBasicMaterial`,this.color=new U(0xffffff),this.map=null,this.linewidth=1,this.linecap=`round`,this.linejoin=`round`,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.linewidth=e.linewidth,this.linecap=e.linecap,this.linejoin=e.linejoin,this.fog=e.fog,this}},Pi=new V,Fi=new V,Ii=new nn,Li=new ui,Ri=new Tr,zi=new V,Bi=new V,Vi=class extends An{constructor(e=new Nr,t=new Ni){super(),this.isLine=!0,this.type=`Line`,this.geometry=e,this.material=t,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.updateMorphTargets()}copy(e,t){return super.copy(e,t),this.morphTargetInfluences=e.morphTargetInfluences===void 0?void 0:e.morphTargetInfluences.slice(),this.morphTargetDictionary=e.morphTargetDictionary===void 0?void 0:Object.assign({},e.morphTargetDictionary),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}computeLineDistances(){let e=this.geometry;if(e.index===null){let t=e.attributes.position,n=[0];for(let e=1,r=t.count;e<r;e++)Pi.fromBufferAttribute(t,e-1),Fi.fromBufferAttribute(t,e),n[e]=n[e-1],n[e]+=Pi.distanceTo(Fi);e.setAttribute(`lineDistance`,new xr(n,1))}else L(`Line.computeLineDistances(): Computation only possible with non-indexed BufferGeometry.`);return this}intersectsFrustum(e){return e.intersectsObject(this)}raycast(e,t){let n=this.geometry,r=this.matrixWorld,i=e.params.Line.threshold,a=n.drawRange;if(n.boundingSphere===null&&n.computeBoundingSphere(),Ri.copy(n.boundingSphere),Ri.applyMatrix4(r),Ri.radius+=i,e.ray.intersectsSphere(Ri)===!1)return;Ii.copy(r).invert(),Li.copy(e.ray).applyMatrix4(Ii);let o=i/((this.scale.x+this.scale.y+this.scale.z)/3),s=o*o,c=this.isLineSegments?2:1,l=n.index,u=n.attributes.position;if(l!==null){let n=Math.max(0,a.start),r=Math.min(l.count,a.start+a.count);for(let i=n,a=r-1;i<a;i+=c){let n=l.getX(i),r=l.getX(i+1),a=Hi(this,e,Li,s,n,r,i);a&&t.push(a)}if(this.isLineLoop){let i=l.getX(r-1),a=l.getX(n),o=Hi(this,e,Li,s,i,a,r-1);o&&t.push(o)}}else{let n=Math.max(0,a.start),r=Math.min(u.count,a.start+a.count);for(let i=n,a=r-1;i<a;i+=c){let n=Hi(this,e,Li,s,i,i+1,i);n&&t.push(n)}if(this.isLineLoop){let i=Hi(this,e,Li,s,r-1,n,r-1);i&&t.push(i)}}}updateMorphTargets(){let e=this.geometry.morphAttributes,t=Object.keys(e);if(t.length>0){let n=e[t[0]];if(n!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let e=0,t=n.length;e<t;e++){let t=n[e].name||String(e);this.morphTargetInfluences.push(0),this.morphTargetDictionary[t]=e}}}}};function Hi(e,t,n,r,i,a,o){let s=e.geometry.attributes.position;if(Pi.fromBufferAttribute(s,i),Fi.fromBufferAttribute(s,a),n.distanceSqToSegment(Pi,Fi,zi,Bi)>r)return;zi.applyMatrix4(e.matrixWorld);let c=t.ray.origin.distanceTo(zi);if(!(c<t.near||c>t.far))return{distance:c,point:Bi.clone().applyMatrix4(e.matrixWorld),index:o,face:null,faceIndex:null,barycoord:null,object:e}}var Ui=new V,Wi=new V,Gi=class extends Vi{constructor(e,t){super(e,t),this.isLineSegments=!0,this.type=`LineSegments`}computeLineDistances(){let e=this.geometry;if(e.index===null){let t=e.attributes.position,n=[];for(let e=0,r=t.count;e<r;e+=2)Ui.fromBufferAttribute(t,e),Wi.fromBufferAttribute(t,e+1),n[e]=e===0?0:n[e-1],n[e+1]=n[e]+Ui.distanceTo(Wi);e.setAttribute(`lineDistance`,new xr(n,1))}else L(`LineSegments.computeLineDistances(): Computation only possible with non-indexed BufferGeometry.`);return this}},Ki=class extends Ur{constructor(e){super(),this.isPointsMaterial=!0,this.type=`PointsMaterial`,this.color=new U(0xffffff),this.map=null,this.alphaMap=null,this.size=1,this.sizeAttenuation=!0,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.alphaMap=e.alphaMap,this.size=e.size,this.sizeAttenuation=e.sizeAttenuation,this.fog=e.fog,this}},qi=new nn,Ji=new ui,Yi=new Tr,Xi=new V,Zi=class extends An{constructor(e=new Nr,t=new Ki){super(),this.isPoints=!0,this.type=`Points`,this.geometry=e,this.material=t,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.updateMorphTargets()}copy(e,t){return super.copy(e,t),this.morphTargetInfluences=e.morphTargetInfluences===void 0?void 0:e.morphTargetInfluences.slice(),this.morphTargetDictionary=e.morphTargetDictionary===void 0?void 0:Object.assign({},e.morphTargetDictionary),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}intersectsFrustum(e){return e.intersectsObject(this)}raycast(e,t){let n=this.geometry,r=this.matrixWorld,i=e.params.Points.threshold,a=n.drawRange;if(n.boundingSphere===null&&n.computeBoundingSphere(),Yi.copy(n.boundingSphere),Yi.applyMatrix4(r),Yi.radius+=i,e.ray.intersectsSphere(Yi)===!1)return;qi.copy(r).invert(),Ji.copy(e.ray).applyMatrix4(qi);let o=i/((this.scale.x+this.scale.y+this.scale.z)/3),s=o*o,c=n.index,l=n.attributes.position;if(c!==null){let n=Math.max(0,a.start),i=Math.min(c.count,a.start+a.count);for(let a=n,o=i;a<o;a++){let n=c.getX(a);Xi.fromBufferAttribute(l,n),Qi(Xi,n,s,r,e,t,this)}}else{let n=Math.max(0,a.start),i=Math.min(l.count,a.start+a.count);for(let a=n,o=i;a<o;a++)Xi.fromBufferAttribute(l,a),Qi(Xi,a,s,r,e,t,this)}}updateMorphTargets(){let e=this.geometry.morphAttributes,t=Object.keys(e);if(t.length>0){let n=e[t[0]];if(n!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let e=0,t=n.length;e<t;e++){let t=n[e].name||String(e);this.morphTargetInfluences.push(0),this.morphTargetDictionary[t]=e}}}}};function Qi(e,t,n,r,i,a,o){let s=Ji.distanceSqToPoint(e);if(s<n){let n=new V;Ji.closestPointToPoint(e,n),n.applyMatrix4(r);let c=i.ray.origin.distanceTo(n);if(c<i.near||c>i.far)return;a.push({distance:c,distanceToRay:Math.sqrt(s),point:n,index:t,face:null,faceIndex:null,barycoord:null,object:o})}}var $i=class extends Xt{constructor(e=[],t=301,n,r,i,a,o,s,c,l){super(e,t,n,r,i,a,o,s,c,l),this.isCubeTexture=!0,this.flipY=!1}get images(){return this.image}set images(e){this.image=e}},ea=class extends Xt{constructor(e,t,n,r,i,a,o,s,c){super(e,t,n,r,i,a,o,s,c),this.isCanvasTexture=!0,this.needsUpdate=!0}},ta=class extends Xt{constructor(e,t,n=g,r,i,o,s=a,c=a,l,u=D,d=1){if(u!==1026&&u!==1027)throw Error(`THREE.DepthTexture: format must be either THREE.DepthFormat or THREE.DepthStencilFormat`);super({width:e,height:t,depth:d},r,i,o,s,c,u,n,l),this.isDepthTexture=!0,this.flipY=!1,this.generateMipmaps=!1,this.compareFunction=null}copy(e){return super.copy(e),this.source=new Kt(Object.assign({},e.image)),this.compareFunction=e.compareFunction,this}toJSON(e){let t=super.toJSON(e);return t.compareFunction=this.compareFunction,t}},na=class extends ta{constructor(e,t=g,n=301,r,i,o=a,s=a,c,l=D){let u={width:e,height:e,depth:1},d=[u,u,u,u,u,u];super(e,e,t,n,r,i,o,s,c,l),this.image=d,this.isCubeDepthTexture=!0,this.isCubeTexture=!0}get images(){return this.image}set images(e){this.image=e}},ra=class extends Xt{constructor(e=null){super(),this.sourceTexture=e,this.isExternalTexture=!0}copy(e){return super.copy(e),this.sourceTexture=e.sourceTexture,this}},ia=class e extends Nr{constructor(e=1,t=1,n=1,r=1,i=1,a=1){super(),this.type=`BoxGeometry`,this.parameters={width:e,height:t,depth:n,widthSegments:r,heightSegments:i,depthSegments:a};let o=this;r=Math.floor(r),i=Math.floor(i),a=Math.floor(a);let s=[],c=[],l=[],u=[],d=0,f=0;p(`z`,`y`,`x`,-1,-1,n,t,e,a,i,0),p(`z`,`y`,`x`,1,-1,n,t,-e,a,i,1),p(`x`,`z`,`y`,1,1,e,n,t,r,a,2),p(`x`,`z`,`y`,1,-1,e,n,-t,r,a,3),p(`x`,`y`,`z`,1,-1,e,t,n,r,i,4),p(`x`,`y`,`z`,-1,-1,e,t,-n,r,i,5),this.setIndex(s),this.setAttribute(`position`,new xr(c,3)),this.setAttribute(`normal`,new xr(l,3)),this.setAttribute(`uv`,new xr(u,2));function p(e,t,n,r,i,a,p,m,h,g,_){let v=a/h,y=p/g,b=a/2,x=p/2,S=m/2,C=h+1,w=g+1,T=0,E=0,D=new V;for(let a=0;a<w;a++){let o=a*y-x;for(let s=0;s<C;s++)D[e]=(s*v-b)*r,D[t]=o*i,D[n]=S,c.push(D.x,D.y,D.z),D[e]=0,D[t]=0,D[n]=m>0?1:-1,l.push(D.x,D.y,D.z),u.push(s/h),u.push(1-a/g),T+=1}for(let e=0;e<g;e++)for(let t=0;t<h;t++){let n=d+t+C*e,r=d+t+C*(e+1),i=d+(t+1)+C*(e+1),a=d+(t+1)+C*e;s.push(n,r,a),s.push(r,i,a),E+=6}o.addGroup(f,E,_),f+=E,d+=T}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(t){return new e(t.width,t.height,t.depth,t.widthSegments,t.heightSegments,t.depthSegments)}},aa=class e extends Nr{constructor(e=1,t=32,n=0,r=Math.PI*2){super(),this.type=`CircleGeometry`,this.parameters={radius:e,segments:t,thetaStart:n,thetaLength:r},t=Math.max(3,t);let i=[],a=[],o=[],s=[],c=new V,l=new B;a.push(0,0,0),o.push(0,0,1),s.push(.5,.5);for(let i=0,u=3;i<=t;i++,u+=3){let d=n+i/t*r;c.x=e*Math.cos(d),c.y=e*Math.sin(d),a.push(c.x,c.y,c.z),o.push(0,0,1),l.x=(a[u]/e+1)/2,l.y=(a[u+1]/e+1)/2,s.push(l.x,l.y)}for(let e=1;e<=t;e++)i.push(e,e+1,0);this.setIndex(i),this.setAttribute(`position`,new xr(a,3)),this.setAttribute(`normal`,new xr(o,3)),this.setAttribute(`uv`,new xr(s,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(t){return new e(t.radius,t.segments,t.thetaStart,t.thetaLength)}},oa=class e extends Nr{constructor(e=1,t=1,n=1,r=1){super(),this.type=`PlaneGeometry`,this.parameters={width:e,height:t,widthSegments:n,heightSegments:r};let i=e/2,a=t/2,o=Math.floor(n),s=Math.floor(r),c=o+1,l=s+1,u=e/o,d=t/s,f=[],p=[],m=[],h=[];for(let e=0;e<l;e++){let t=e*d-a;for(let n=0;n<c;n++){let r=n*u-i;p.push(r,-t,0),m.push(0,0,1),h.push(n/o),h.push(1-e/s)}}for(let e=0;e<s;e++)for(let t=0;t<o;t++){let n=t+c*e,r=t+c*(e+1),i=t+1+c*(e+1),a=t+1+c*e;f.push(n,r,a),f.push(r,i,a)}this.setIndex(f),this.setAttribute(`position`,new xr(p,3)),this.setAttribute(`normal`,new xr(m,3)),this.setAttribute(`uv`,new xr(h,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(t){return new e(t.width,t.height,t.widthSegments,t.heightSegments)}},sa=class e extends Nr{constructor(e=1,t=32,n=16,r=0,i=Math.PI*2,a=0,o=Math.PI){super(),this.type=`SphereGeometry`,this.parameters={radius:e,widthSegments:t,heightSegments:n,phiStart:r,phiLength:i,thetaStart:a,thetaLength:o},t=Math.max(3,Math.floor(t)),n=Math.max(2,Math.floor(n));let s=Math.min(a+o,Math.PI),c=0,l=[],u=new V,d=new V,f=[],p=[],m=[],h=[];for(let f=0;f<=n;f++){let g=[],_=f/n,v=a+_*o,y=e*Math.cos(v),b=Math.sqrt(e*e-y*y),x=0;f===0&&a===0?x=.5/t:f===n&&s===Math.PI&&(x=-.5/t);for(let e=0;e<=t;e++){let n=e/t,a=r+n*i;u.x=-b*Math.cos(a),u.y=y,u.z=b*Math.sin(a),p.push(u.x,u.y,u.z),d.copy(u).normalize(),m.push(d.x,d.y,d.z),h.push(n+x,1-_),g.push(c++)}l.push(g)}for(let e=0;e<n;e++)for(let r=0;r<t;r++){let t=l[e][r+1],i=l[e][r],o=l[e+1][r],c=l[e+1][r+1];(e!==0||a>0)&&f.push(t,i,c),(e!==n-1||s<Math.PI)&&f.push(i,o,c)}this.setIndex(f),this.setAttribute(`position`,new xr(p,3)),this.setAttribute(`normal`,new xr(m,3)),this.setAttribute(`uv`,new xr(h,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(t){return new e(t.radius,t.widthSegments,t.heightSegments,t.phiStart,t.phiLength,t.thetaStart,t.thetaLength)}};function ca(e){let t={};for(let n in e){t[n]={};for(let r in e[n]){let i=e[n][r];if(ua(i))i.isRenderTargetTexture?(L(`UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms().`),t[n][r]=null):t[n][r]=i.clone();else if(Array.isArray(i)){if(ua(i[0])){let e=[];for(let t=0,n=i.length;t<n;t++)e[t]=i[t].clone();t[n][r]=e}else t[n][r]=i.slice()}else t[n][r]=i}}return t}function la(e){let t={};for(let n=0;n<e.length;n++){let r=ca(e[n]);for(let e in r)t[e]=r[e]}return t}function ua(e){return e&&(e.isColor||e.isMatrix3||e.isMatrix4||e.isVector2||e.isVector3||e.isVector4||e.isTexture||e.isQuaternion)}function da(e){let t=[];for(let n=0;n<e.length;n++)t.push(e[n].clone());return t}function fa(e){let t=e.getRenderTarget();return t===null?e.outputColorSpace:t.isXRRenderTarget===!0?t.texture.colorSpace:Bt.workingColorSpace}var pa={clone:ca,merge:la},ma=`void main() {
	gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,ha=`void main() {
	gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 );
}`,ga=class extends Ur{constructor(e){super(),this.isShaderMaterial=!0,this.type=`ShaderMaterial`,this.defines={},this.uniforms={},this.uniformsGroups=[],this.vertexShader=ma,this.fragmentShader=ha,this.linewidth=1,this.wireframe=!1,this.wireframeLinewidth=1,this.fog=!1,this.lights=!1,this.clipping=!1,this.forceSinglePass=!0,this.extensions={clipCullDistance:!1,multiDraw:!1},this.defaultAttributeValues={color:[1,1,1],uv:[0,0],uv1:[0,0]},this.index0AttributeName=void 0,this.uniformsNeedUpdate=!1,this.glslVersion=null,e!==void 0&&this.setValues(e)}copy(e){return super.copy(e),this.fragmentShader=e.fragmentShader,this.vertexShader=e.vertexShader,this.uniforms=ca(e.uniforms),this.uniformsGroups=da(e.uniformsGroups),this.defines=Object.assign({},e.defines),this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.fog=e.fog,this.lights=e.lights,this.clipping=e.clipping,this.extensions=Object.assign({},e.extensions),this.glslVersion=e.glslVersion,this.defaultAttributeValues=Object.assign({},e.defaultAttributeValues),this.index0AttributeName=e.index0AttributeName,this.uniformsNeedUpdate=e.uniformsNeedUpdate,this}toJSON(e){let t=super.toJSON(e);t.glslVersion=this.glslVersion,t.uniforms={};for(let n in this.uniforms){let r=this.uniforms[n].value;r&&r.isTexture?t.uniforms[n]={type:`t`,value:r.toJSON(e).uuid}:r&&r.isColor?t.uniforms[n]={type:`c`,value:r.getHex()}:r&&r.isVector2?t.uniforms[n]={type:`v2`,value:r.toArray()}:r&&r.isVector3?t.uniforms[n]={type:`v3`,value:r.toArray()}:r&&r.isVector4?t.uniforms[n]={type:`v4`,value:r.toArray()}:r&&r.isMatrix3?t.uniforms[n]={type:`m3`,value:r.toArray()}:r&&r.isMatrix4?t.uniforms[n]={type:`m4`,value:r.toArray()}:t.uniforms[n]={value:r}}Object.keys(this.defines).length>0&&(t.defines=this.defines),t.vertexShader=this.vertexShader,t.fragmentShader=this.fragmentShader,t.lights=this.lights,t.clipping=this.clipping;let n={};for(let e in this.extensions)this.extensions[e]===!0&&(n[e]=!0);return Object.keys(n).length>0&&(t.extensions=n),t}fromJSON(e,t){if(super.fromJSON(e,t),e.uniforms!==void 0)for(let n in e.uniforms){let r=e.uniforms[n];switch(this.uniforms[n]={},r.type){case`t`:this.uniforms[n].value=t[r.value]||null;break;case`c`:this.uniforms[n].value=new U().setHex(r.value);break;case`v2`:this.uniforms[n].value=new B().fromArray(r.value);break;case`v3`:this.uniforms[n].value=new V().fromArray(r.value);break;case`v4`:this.uniforms[n].value=new Zt().fromArray(r.value);break;case`m3`:this.uniforms[n].value=new H().fromArray(r.value);break;case`m4`:this.uniforms[n].value=new nn().fromArray(r.value);break;default:this.uniforms[n].value=r.value}}if(e.defines!==void 0&&(this.defines=e.defines),e.vertexShader!==void 0&&(this.vertexShader=e.vertexShader),e.fragmentShader!==void 0&&(this.fragmentShader=e.fragmentShader),e.glslVersion!==void 0&&(this.glslVersion=e.glslVersion),e.extensions!==void 0)for(let t in e.extensions)this.extensions[t]=e.extensions[t];return e.lights!==void 0&&(this.lights=e.lights),e.clipping!==void 0&&(this.clipping=e.clipping),this}},_a=class extends ga{constructor(e){super(e),this.isRawShaderMaterial=!0,this.type=`RawShaderMaterial`}},va=class extends Ur{constructor(e){super(),this.isMeshDepthMaterial=!0,this.type=`MeshDepthMaterial`,this.depthPacking=Be,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.wireframe=!1,this.wireframeLinewidth=1,this.setValues(e)}copy(e){return super.copy(e),this.depthPacking=e.depthPacking,this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this}},ya=class extends Ur{constructor(e){super(),this.isMeshDistanceMaterial=!0,this.type=`MeshDistanceMaterial`,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.setValues(e)}copy(e){return super.copy(e),this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this}};function ba(e,t){return!e||e.constructor===t?e:typeof t.BYTES_PER_ELEMENT==`number`?new t(e):Array.prototype.slice.call(e)}function xa(e){return e!==void 0&&e.inTangents!==void 0&&e.outTangents!==void 0}var Sa=class{constructor(e,t,n,r){this.parameterPositions=e,this._cachedIndex=0,this.resultBuffer=r===void 0?new t.constructor(n):r,this.sampleValues=t,this.valueSize=n,this.settings=null,this.DefaultSettings_={}}evaluate(e){let t=this.parameterPositions,n=this._cachedIndex,r=t[n],i=t[n-1];e:{t:{let a;n:{r:if(!(e<r)){for(let a=n+2;;){if(r===void 0){if(e<i)break r;return n=t.length,this._cachedIndex=n,this.copySampleValue_(n-1)}if(n===a)break;if(i=r,r=t[++n],e<r)break t}a=t.length;break n}if(!(e>=i)){let o=t[1];e<o&&(n=2,i=o);for(let a=n-2;;){if(i===void 0)return this._cachedIndex=0,this.copySampleValue_(0);if(n===a)break;if(r=i,i=t[--n-1],e>=i)break t}a=n,n=0;break n}break e}for(;n<a;){let r=n+a>>>1;e<t[r]?a=r:n=r+1}if(r=t[n],i=t[n-1],i===void 0)return this._cachedIndex=0,this.copySampleValue_(0);if(r===void 0)return n=t.length,this._cachedIndex=n,this.copySampleValue_(n-1)}this._cachedIndex=n,this.intervalChanged_(n,i,r)}return this.interpolate_(n,i,e,r)}getSettings_(){return this.settings||this.DefaultSettings_}copySampleValue_(e){let t=this.resultBuffer,n=this.sampleValues,r=this.valueSize,i=e*r;for(let e=0;e!==r;++e)t[e]=n[i+e];return t}interpolate_(){throw Error(`THREE.Interpolant: Call to abstract method.`)}intervalChanged_(){}},Ca=class extends Sa{constructor(e,t,n,r){super(e,t,n,r),this._weightPrev=-0,this._offsetPrev=-0,this._weightNext=-0,this._offsetNext=-0,this.DefaultSettings_={endingStart:F,endingEnd:F}}intervalChanged_(e,t,n){let r=this.parameterPositions,i=e-2,a=e+1,o=r[i],s=r[a];if(o===void 0)switch(this.getSettings_().endingStart){case ze:i=e,o=2*t-n;break;case I:i=r.length-2,o=t+r[i]-r[i+1];break;default:i=e,o=n}if(s===void 0)switch(this.getSettings_().endingEnd){case ze:a=e,s=2*n-t;break;case I:a=1,s=n+r[1]-r[0];break;default:a=e-1,s=t}let c=(n-t)*.5,l=this.valueSize;this._weightPrev=c/(t-o),this._weightNext=c/(s-n),this._offsetPrev=i*l,this._offsetNext=a*l}interpolate_(e,t,n,r){let i=this.resultBuffer,a=this.sampleValues,o=this.valueSize,s=e*o,c=s-o,l=this._offsetPrev,u=this._offsetNext,d=this._weightPrev,f=this._weightNext,p=(n-t)/(r-t),m=p*p,h=m*p,g=-d*h+2*d*m-d*p,_=(1+d)*h+(-1.5-2*d)*m+(-.5+d)*p+1,v=(-1-f)*h+(1.5+f)*m+.5*p,y=f*h-f*m;for(let e=0;e!==o;++e)i[e]=g*a[l+e]+_*a[c+e]+v*a[s+e]+y*a[u+e];return i}},wa=class extends Sa{constructor(e,t,n,r){super(e,t,n,r)}interpolate_(e,t,n,r){let i=this.resultBuffer,a=this.sampleValues,o=this.valueSize,s=e*o,c=s-o,l=(n-t)/(r-t),u=1-l;for(let e=0;e!==o;++e)i[e]=a[c+e]*u+a[s+e]*l;return i}},Ta=class extends Sa{constructor(e,t,n,r){super(e,t,n,r)}interpolate_(e){return this.copySampleValue_(e-1)}},Ea=class extends Sa{interpolate_(e,t,n,r){let i=this.resultBuffer,a=this.sampleValues,o=this.valueSize,s=e*o,c=s-o,l=this.inTangents,u=this.outTangents;if(!l||!u){let e=(n-t)/(r-t),l=1-e;for(let t=0;t!==o;++t)i[t]=a[c+t]*l+a[s+t]*e;return i}let d=o*2,f=e-1;for(let p=0;p!==o;++p){let o=a[c+p],m=a[s+p],h=f*d+p*2,g=u[h],_=u[h+1],v=e*d+p*2,y=l[v],b=l[v+1],x=ka(n,t,g,y,r);i[p]=Da(x,o,_,b,m)}return i}};function Da(e,t,n,r,i){let a=1-e;return a*a*a*t+3*a*a*e*n+3*a*e*e*r+e*e*e*i}function Oa(e,t,n,r,i){let a=1-e;return 3*a*a*(n-t)+6*a*e*(r-n)+3*e*e*(i-r)}function ka(e,t,n,r,i){let a=(e-t)/(i-t);for(let o=0;o<8;o++){let o=Da(a,t,n,r,i)-e;if(Math.abs(o)<1e-10)break;let s=Oa(a,t,n,r,i);if(Math.abs(s)<1e-10)break;a=Math.max(0,Math.min(1,a-o/s))}return a}var Aa=class{constructor(e,t,n,r){if(e===void 0)throw Error(`THREE.KeyframeTrack: track name is undefined`);if(t===void 0||t.length===0)throw Error(`THREE.KeyframeTrack: no keyframes in track named `+e);this.name=e,this.times=ba(t,this.TimeBufferType),this.values=ba(n,this.ValueBufferType),this.setInterpolation(r||this.DefaultInterpolation)}static toJSON(e){let t=e.constructor,n;if(t.toJSON!==this.toJSON)n=t.toJSON(e);else{n={name:e.name,times:ba(e.times,Array),values:ba(e.values,Array)};let t=e.getInterpolation();t!==e.DefaultInterpolation&&(n.interpolation=t),xa(e.settings)&&(n.settings={inTangents:ba(e.settings.inTangents,Array),outTangents:ba(e.settings.outTangents,Array)})}return n.type=e.ValueTypeName,n}InterpolantFactoryMethodDiscrete(e){return new Ta(this.times,this.values,this.getValueSize(),e)}InterpolantFactoryMethodLinear(e){return new wa(this.times,this.values,this.getValueSize(),e)}InterpolantFactoryMethodSmooth(e){return new Ca(this.times,this.values,this.getValueSize(),e)}InterpolantFactoryMethodBezier(e){let t=new Ea(this.times,this.values,this.getValueSize(),e);return this.settings&&(t.inTangents=this.settings.inTangents,t.outTangents=this.settings.outTangents),t}setInterpolation(e){let t;switch(e){case P:t=this.InterpolantFactoryMethodDiscrete;break;case Ie:t=this.InterpolantFactoryMethodLinear;break;case Le:t=this.InterpolantFactoryMethodSmooth;break;case Re:t=this.InterpolantFactoryMethodBezier}if(t===void 0){let t=`unsupported interpolation for `+this.ValueTypeName+` keyframe track named `+this.name;if(this.createInterpolant===void 0){if(e!==this.DefaultInterpolation)this.setInterpolation(this.DefaultInterpolation);else throw Error(t)}return L(`KeyframeTrack:`,t),this}return this.createInterpolant=t,this}getInterpolation(){switch(this.createInterpolant){case this.InterpolantFactoryMethodDiscrete:return P;case this.InterpolantFactoryMethodLinear:return Ie;case this.InterpolantFactoryMethodSmooth:return Le;case this.InterpolantFactoryMethodBezier:return Re}}getValueSize(){return this.values.length/this.times.length}shift(e){if(e!==0){let t=this.times;for(let n=0,r=t.length;n!==r;++n)t[n]+=e;xa(this.settings)&&(ja(this.settings.inTangents,e),ja(this.settings.outTangents,e))}return this}scale(e){if(e!==1){let t=this.times;for(let n=0,r=t.length;n!==r;++n)t[n]*=e;xa(this.settings)&&(Ma(this.settings.inTangents,e),Ma(this.settings.outTangents,e))}return this}trim(e,t){let n=this.times,r=n.length,i=0,a=r-1;for(;i!==r&&n[i]<e;)++i;for(;a!==-1&&n[a]>t;)--a;if(++a,i!==0||a!==r){i>=a&&(a=Math.max(a,1),i=a-1);let e=this.getValueSize();this.times=n.slice(i,a),this.values=this.values.slice(i*e,a*e)}return this}validate(){let e=!0,t=this.getValueSize();t-Math.floor(t)!==0&&(R(`KeyframeTrack: Invalid value size in track.`,this),e=!1);let n=this.times,r=this.values,i=n.length;i===0&&(R(`KeyframeTrack: Track is empty.`,this),e=!1);let a=null;for(let t=0;t!==i;t++){let r=n[t];if(typeof r==`number`&&isNaN(r)){R(`KeyframeTrack: Time is not a valid number.`,this,t,r),e=!1;break}if(a!==null&&a>r){R(`KeyframeTrack: Out of order keys.`,this,t,r,a),e=!1;break}a=r}if(r!==void 0&&Xe(r))for(let t=0,n=r.length;t!==n;++t){let n=r[t];if(isNaN(n)){R(`KeyframeTrack: Value is not a valid number.`,this,t,n),e=!1;break}}return e}optimize(){let e=this.times.slice(),t=this.values.slice(),n=this.getValueSize(),r=this.getInterpolation()===Le,i=e.length-1,a=1;for(let o=1;o<i;++o){let i=!1,s=e[o];if(s!==e[o+1]&&(o!==1||s!==e[0])){if(r)i=!0;else{let e=o*n,r=e-n,a=e+n;for(let o=0;o!==n;++o){let n=t[e+o];if(n!==t[r+o]||n!==t[a+o]){i=!0;break}}}}if(i){if(o!==a){e[a]=e[o];let r=o*n,i=a*n;for(let e=0;e!==n;++e)t[i+e]=t[r+e]}++a}}if(i>0){e[a]=e[i];for(let e=i*n,r=a*n,o=0;o!==n;++o)t[r+o]=t[e+o];++a}return a===e.length?(this.times=e,this.values=t):(this.times=e.slice(0,a),this.values=t.slice(0,a*n)),this}clone(){let e=this.times.slice(),t=this.values.slice(),n=new this.constructor(this.name,e,t);return n.createInterpolant=this.createInterpolant,xa(this.settings)&&(n.settings={inTangents:this.settings.inTangents.slice(),outTangents:this.settings.outTangents.slice()}),n}};function ja(e,t){for(let n=0,r=e.length;n!==r;n+=2)e[n]+=t}function Ma(e,t){for(let n=0,r=e.length;n!==r;n+=2)e[n]*=t}Aa.prototype.ValueTypeName=``,Aa.prototype.TimeBufferType=Float32Array,Aa.prototype.ValueBufferType=Float32Array,Aa.prototype.DefaultInterpolation=Ie;var Na=class extends Aa{constructor(e,t,n){super(e,t,n)}};Na.prototype.ValueTypeName=`bool`,Na.prototype.ValueBufferType=Array,Na.prototype.DefaultInterpolation=P,Na.prototype.InterpolantFactoryMethodLinear=void 0,Na.prototype.InterpolantFactoryMethodSmooth=void 0;var Pa=class extends Aa{constructor(e,t,n,r){super(e,t,n,r)}};Pa.prototype.ValueTypeName=`color`;var Fa=class extends Aa{constructor(e,t,n,r){super(e,t,n,r)}};Fa.prototype.ValueTypeName=`number`;var Ia=class extends Sa{constructor(e,t,n,r){super(e,t,n,r)}interpolate_(e,t,n,r){let i=this.resultBuffer,a=this.sampleValues,o=this.valueSize,s=(n-t)/(r-t),c=e*o;for(let e=c+o;c!==e;c+=4)Nt.slerpFlat(i,0,a,c-o,a,c,s);return i}},La=class extends Aa{constructor(e,t,n,r){super(e,t,n,r)}InterpolantFactoryMethodLinear(e){return new Ia(this.times,this.values,this.getValueSize(),e)}};La.prototype.ValueTypeName=`quaternion`,La.prototype.InterpolantFactoryMethodSmooth=void 0;var Ra=class extends Aa{constructor(e,t,n){super(e,t,n)}};Ra.prototype.ValueTypeName=`string`,Ra.prototype.ValueBufferType=Array,Ra.prototype.DefaultInterpolation=P,Ra.prototype.InterpolantFactoryMethodLinear=void 0,Ra.prototype.InterpolantFactoryMethodSmooth=void 0;var za=class extends Aa{constructor(e,t,n,r){super(e,t,n,r)}};za.prototype.ValueTypeName=`vector`;var Ba=new V,Va=new Nt,Ha=new V,Ua=class extends An{constructor(){super(),this.isCamera=!0,this.type=`Camera`,this.matrixWorldInverse=new nn,this.projectionMatrix=new nn,this.projectionMatrixInverse=new nn,this.coordinateSystem=Je,this._reversedDepth=!1}get reversedDepth(){return this._reversedDepth}copy(e,t){return super.copy(e,t),this.matrixWorldInverse.copy(e.matrixWorldInverse),this.projectionMatrix.copy(e.projectionMatrix),this.projectionMatrixInverse.copy(e.projectionMatrixInverse),this.coordinateSystem=e.coordinateSystem,this}getWorldDirection(e){return super.getWorldDirection(e).negate()}updateMatrixWorld(e){super.updateMatrixWorld(e),this.matrixWorld.decompose(Ba,Va,Ha),Ha.x===1&&Ha.y===1&&Ha.z===1?this.matrixWorldInverse.copy(this.matrixWorld).invert():this.matrixWorldInverse.compose(Ba,Va,Ha.set(1,1,1)).invert()}updateWorldMatrix(e,t,n=!1){super.updateWorldMatrix(e,t,n),this.matrixWorld.decompose(Ba,Va,Ha),Ha.x===1&&Ha.y===1&&Ha.z===1?this.matrixWorldInverse.copy(this.matrixWorld).invert():this.matrixWorldInverse.compose(Ba,Va,Ha.set(1,1,1)).invert()}clone(){return new this.constructor().copy(this)}},Wa=new V,Ga=new B,Ka=new B,qa=class extends Ua{constructor(e=50,t=1,n=.1,r=2e3){super(),this.isPerspectiveCamera=!0,this.type=`PerspectiveCamera`,this.fov=e,this.zoom=1,this.near=n,this.far=r,this.focus=10,this.aspect=t,this.view=null,this.filmGauge=35,this.filmOffset=0,this.updateProjectionMatrix()}copy(e,t){return super.copy(e,t),this.fov=e.fov,this.zoom=e.zoom,this.near=e.near,this.far=e.far,this.focus=e.focus,this.aspect=e.aspect,this.view=e.view===null?null:Object.assign({},e.view),this.filmGauge=e.filmGauge,this.filmOffset=e.filmOffset,this}setFocalLength(e){let t=.5*this.getFilmHeight()/e;this.fov=lt*2*Math.atan(t),this.updateProjectionMatrix()}getFocalLength(){let e=Math.tan(ct*.5*this.fov);return .5*this.getFilmHeight()/e}getEffectiveFOV(){return lt*2*Math.atan(Math.tan(ct*.5*this.fov)/this.zoom)}getFilmWidth(){return this.filmGauge*Math.min(this.aspect,1)}getFilmHeight(){return this.filmGauge/Math.max(this.aspect,1)}getViewBounds(e,t,n){Wa.set(-1,-1,.5).applyMatrix4(this.projectionMatrixInverse),t.set(Wa.x,Wa.y).multiplyScalar(-e/Wa.z),Wa.set(1,1,.5).applyMatrix4(this.projectionMatrixInverse),n.set(Wa.x,Wa.y).multiplyScalar(-e/Wa.z)}getViewSize(e,t){return this.getViewBounds(e,Ga,Ka),t.subVectors(Ka,Ga)}setViewOffset(e,t,n,r,i,a){this.aspect=e/t,this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=t,this.view.offsetX=n,this.view.offsetY=r,this.view.width=i,this.view.height=a,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){let e=this.near,t=e*Math.tan(ct*.5*this.fov)/this.zoom,n=2*t,r=this.aspect*n,i=-.5*r,a=this.view;if(this.view!==null&&this.view.enabled){let e=a.fullWidth,o=a.fullHeight;i+=a.offsetX*r/e,t-=a.offsetY*n/o,r*=a.width/e,n*=a.height/o}let o=this.filmOffset;o!==0&&(i+=e*o/this.getFilmWidth()),this.projectionMatrix.makePerspective(i,i+r,t,t-n,e,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){let t=super.toJSON(e);return t.object.fov=this.fov,t.object.zoom=this.zoom,t.object.near=this.near,t.object.far=this.far,t.object.focus=this.focus,t.object.aspect=this.aspect,this.view!==null&&(t.object.view=Object.assign({},this.view)),t.object.filmGauge=this.filmGauge,t.object.filmOffset=this.filmOffset,t}},Ja=class extends Ua{constructor(e=-1,t=1,n=1,r=-1,i=.1,a=2e3){super(),this.isOrthographicCamera=!0,this.type=`OrthographicCamera`,this.zoom=1,this.view=null,this.left=e,this.right=t,this.top=n,this.bottom=r,this.near=i,this.far=a,this.updateProjectionMatrix()}copy(e,t){return super.copy(e,t),this.left=e.left,this.right=e.right,this.top=e.top,this.bottom=e.bottom,this.near=e.near,this.far=e.far,this.zoom=e.zoom,this.view=e.view===null?null:Object.assign({},e.view),this}setViewOffset(e,t,n,r,i,a){this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=t,this.view.offsetX=n,this.view.offsetY=r,this.view.width=i,this.view.height=a,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){let e=(this.right-this.left)/(2*this.zoom),t=(this.top-this.bottom)/(2*this.zoom),n=(this.right+this.left)/2,r=(this.top+this.bottom)/2,i=n-e,a=n+e,o=r+t,s=r-t;if(this.view!==null&&this.view.enabled){let e=(this.right-this.left)/this.view.fullWidth/this.zoom,t=(this.top-this.bottom)/this.view.fullHeight/this.zoom;i+=e*this.view.offsetX,a=i+e*this.view.width,o-=t*this.view.offsetY,s=o-t*this.view.height}this.projectionMatrix.makeOrthographic(i,a,o,s,this.near,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){let t=super.toJSON(e);return t.object.zoom=this.zoom,t.object.left=this.left,t.object.right=this.right,t.object.top=this.top,t.object.bottom=this.bottom,t.object.near=this.near,t.object.far=this.far,this.view!==null&&(t.object.view=Object.assign({},this.view)),t}},Ya=-90,Xa=1,Za=class extends An{constructor(e,t,n){super(),this.type=`CubeCamera`,this.renderTarget=n,this.coordinateSystem=null,this.activeMipmapLevel=0;let r=new qa(Ya,Xa,e,t);r.layers=this.layers,this.add(r);let i=new qa(Ya,Xa,e,t);i.layers=this.layers,this.add(i);let a=new qa(Ya,Xa,e,t);a.layers=this.layers,this.add(a);let o=new qa(Ya,Xa,e,t);o.layers=this.layers,this.add(o);let s=new qa(Ya,Xa,e,t);s.layers=this.layers,this.add(s);let c=new qa(Ya,Xa,e,t);c.layers=this.layers,this.add(c)}updateCoordinateSystem(){let e=this.coordinateSystem,t=this.children.concat(),[n,r,i,a,o,s]=t;for(let e of t)this.remove(e);if(e===2e3)n.up.set(0,1,0),n.lookAt(1,0,0),r.up.set(0,1,0),r.lookAt(-1,0,0),i.up.set(0,0,-1),i.lookAt(0,1,0),a.up.set(0,0,1),a.lookAt(0,-1,0),o.up.set(0,1,0),o.lookAt(0,0,1),s.up.set(0,1,0),s.lookAt(0,0,-1);else if(e===2001)n.up.set(0,-1,0),n.lookAt(-1,0,0),r.up.set(0,-1,0),r.lookAt(1,0,0),i.up.set(0,0,1),i.lookAt(0,1,0),a.up.set(0,0,-1),a.lookAt(0,-1,0),o.up.set(0,-1,0),o.lookAt(0,0,1),s.up.set(0,-1,0),s.lookAt(0,0,-1);else throw Error(`THREE.CubeCamera.updateCoordinateSystem(): Invalid coordinate system: `+e);for(let e of t)this.add(e),e.updateMatrixWorld()}update(e,t){this.parent===null&&this.updateMatrixWorld();let{renderTarget:n,activeMipmapLevel:r}=this;this.coordinateSystem!==e.coordinateSystem&&(this.coordinateSystem=e.coordinateSystem,this.updateCoordinateSystem());let[i,a,o,s,c,l]=this.children,u=e.getRenderTarget(),d=e.getActiveCubeFace(),f=e.getActiveMipmapLevel(),p=e.xr.enabled;e.xr.enabled=!1;let m=n.texture.mipmapsAutoUpdate;n.texture.mipmapsAutoUpdate=!1;let h=!1;h=e.isWebGLRenderer===!0?e.state.buffers.depth.getReversed():e.reversedDepthBuffer,e.setRenderTarget(n,0,r),h&&e.autoClear===!1&&e.clearDepth(),e.render(t,i),e.setRenderTarget(n,1,r),h&&e.autoClear===!1&&e.clearDepth(),e.render(t,a),e.setRenderTarget(n,2,r),h&&e.autoClear===!1&&e.clearDepth(),e.render(t,o),e.setRenderTarget(n,3,r),h&&e.autoClear===!1&&e.clearDepth(),e.render(t,s),e.setRenderTarget(n,4,r),h&&e.autoClear===!1&&e.clearDepth(),e.render(t,c),n.texture.mipmapsAutoUpdate=m,e.setRenderTarget(n,5,r),h&&e.autoClear===!1&&e.clearDepth(),e.render(t,l),e.setRenderTarget(u,d,f),e.xr.enabled=p,n.texture.needsPMREMUpdate=!0}},Qa=class extends qa{constructor(e=[]){super(),this.isArrayCamera=!0,this.isMultiViewCamera=!1,this.cameras=e,this.perCameraFrustumCulled=!1}},$a=class{constructor(){this._previousTime=0,this._currentTime=0,this._startTime=performance.now(),this._delta=0,this._elapsed=0,this._timescale=1,this._document=null,this._pageVisibilityHandler=null}connect(e){this._document=e,e.hidden!==void 0&&(this._pageVisibilityHandler=eo.bind(this),e.addEventListener(`visibilitychange`,this._pageVisibilityHandler,!1))}disconnect(){this._pageVisibilityHandler!==null&&(this._document.removeEventListener(`visibilitychange`,this._pageVisibilityHandler),this._pageVisibilityHandler=null),this._document=null}getDelta(){return this._delta/1e3}getElapsed(){return this._elapsed/1e3}getTimescale(){return this._timescale}setTimescale(e){return this._timescale=e,this}reset(){return this._currentTime=performance.now()-this._startTime,this}dispose(){this.disconnect()}update(e){return this._pageVisibilityHandler!==null&&this._document.hidden===!0?this._delta=0:(this._previousTime=this._currentTime,this._currentTime=(e===void 0?performance.now():e)-this._startTime,this._delta=(this._currentTime-this._previousTime)*this._timescale,this._elapsed+=this._delta),this}};function eo(){this._document.hidden===!1&&this.reset()}var to=`\\[\\]\\.:\\/`,no=RegExp(`[\\[\\]\\.:\\/]`,`g`),ro=`[^\\[\\]\\.:\\/]`,io=`[^`+to.replace(`\\.`,``)+`]`,ao=`((?:WC+[\\/:])*)`.replace(`WC`,ro),oo=`(WCOD+)?`.replace(`WCOD`,io),so=`(?:\\.(WC+)(?:\\[(.+)\\])?)?`.replace(`WC`,ro),co=`\\.(WC+)(?:\\[(.+)\\])?`.replace(`WC`,ro),lo=RegExp(`^`+ao+oo+so+co+`$`),uo=[`material`,`materials`,`bones`,`map`],fo=class{constructor(e,t,n){let r=n||po.parseTrackName(t);this._targetGroup=e,this._bindings=e.subscribe_(t,r)}getValue(e,t){this.bind();let n=this._targetGroup.nCachedObjects_,r=this._bindings[n];r!==void 0&&r.getValue(e,t)}setValue(e,t){let n=this._bindings;for(let r=this._targetGroup.nCachedObjects_,i=n.length;r!==i;++r)n[r].setValue(e,t)}bind(){let e=this._bindings;for(let t=this._targetGroup.nCachedObjects_,n=e.length;t!==n;++t)e[t].bind()}unbind(){let e=this._bindings;for(let t=this._targetGroup.nCachedObjects_,n=e.length;t!==n;++t)e[t].unbind()}},po=class e{constructor(t,n,r){this.path=n,this.parsedPath=r||e.parseTrackName(n),this.node=e.findNode(t,this.parsedPath.nodeName),this.rootNode=t,this.getValue=this._getValue_unbound,this.setValue=this._setValue_unbound}static create(t,n,r){return t&&t.isAnimationObjectGroup?new e.Composite(t,n,r):new e(t,n,r)}static sanitizeNodeName(e){return e.replace(/\s/g,`_`).replace(no,``)}static parseTrackName(e){let t=lo.exec(e);if(t===null)throw Error(`THREE.PropertyBinding: Cannot parse trackName: `+e);let n={nodeName:t[2],objectName:t[3],objectIndex:t[4],propertyName:t[5],propertyIndex:t[6]},r=n.nodeName&&n.nodeName.lastIndexOf(`.`);if(r!==void 0&&r!==-1){let e=n.nodeName.substring(r+1);uo.indexOf(e)!==-1&&(n.nodeName=n.nodeName.substring(0,r),n.objectName=e)}if(n.propertyName===null||n.propertyName.length===0)throw Error(`THREE.PropertyBinding: can not parse propertyName from trackName: `+e);return n}static findNode(e,t){if(t===void 0||t===``||t===`.`||t===-1||t===e.name||t===e.uuid)return e;if(e.skeleton){let n=e.skeleton.getBoneByName(t);if(n!==void 0)return n}if(e.children){let n=function(e){for(let r=0;r<e.length;r++){let i=e[r];if(i.name===t||i.uuid===t)return i;let a=n(i.children);if(a)return a}return null},r=n(e.children);if(r)return r}return null}_getValue_unavailable(){}_setValue_unavailable(){}_getValue_direct(e,t){e[t]=this.targetObject[this.propertyName]}_getValue_array(e,t){let n=this.resolvedProperty;for(let r=0,i=n.length;r!==i;++r)e[t++]=n[r]}_getValue_arrayElement(e,t){e[t]=this.resolvedProperty[this.propertyIndex]}_getValue_toArray(e,t){this.resolvedProperty.toArray(e,t)}_setValue_direct(e,t){this.targetObject[this.propertyName]=e[t]}_setValue_direct_setNeedsUpdate(e,t){this.targetObject[this.propertyName]=e[t],this.targetObject.needsUpdate=!0}_setValue_direct_setMatrixWorldNeedsUpdate(e,t){this.targetObject[this.propertyName]=e[t],this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_array(e,t){let n=this.resolvedProperty;for(let r=0,i=n.length;r!==i;++r)n[r]=e[t++]}_setValue_array_setNeedsUpdate(e,t){let n=this.resolvedProperty;for(let r=0,i=n.length;r!==i;++r)n[r]=e[t++];this.targetObject.needsUpdate=!0}_setValue_array_setMatrixWorldNeedsUpdate(e,t){let n=this.resolvedProperty;for(let r=0,i=n.length;r!==i;++r)n[r]=e[t++];this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_arrayElement(e,t){this.resolvedProperty[this.propertyIndex]=e[t]}_setValue_arrayElement_setNeedsUpdate(e,t){this.resolvedProperty[this.propertyIndex]=e[t],this.targetObject.needsUpdate=!0}_setValue_arrayElement_setMatrixWorldNeedsUpdate(e,t){this.resolvedProperty[this.propertyIndex]=e[t],this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_fromArray(e,t){this.resolvedProperty.fromArray(e,t)}_setValue_fromArray_setNeedsUpdate(e,t){this.resolvedProperty.fromArray(e,t),this.targetObject.needsUpdate=!0}_setValue_fromArray_setMatrixWorldNeedsUpdate(e,t){this.resolvedProperty.fromArray(e,t),this.targetObject.matrixWorldNeedsUpdate=!0}_getValue_unbound(e,t){this.bind(),this.getValue(e,t)}_setValue_unbound(e,t){this.bind(),this.setValue(e,t)}bind(){let t=this.node,n=this.parsedPath,r=n.objectName,i=n.propertyName,a=n.propertyIndex;if(t||(t=e.findNode(this.rootNode,n.nodeName),this.node=t),this.getValue=this._getValue_unavailable,this.setValue=this._setValue_unavailable,!t){L(`PropertyBinding: No target node found for track: `+this.path+`.`);return}if(r){let e=n.objectIndex;switch(r){case`materials`:if(!t.material){R(`PropertyBinding: Can not bind to material as node does not have a material.`,this);return}if(!t.material.materials){R(`PropertyBinding: Can not bind to material.materials as node.material does not have a materials array.`,this);return}t=t.material.materials;break;case`bones`:if(!t.skeleton){R(`PropertyBinding: Can not bind to bones as node does not have a skeleton.`,this);return}t=t.skeleton.bones;for(let n=0;n<t.length;n++)if(t[n].name===e){e=n;break}break;case`map`:if(`map`in t){t=t.map;break}if(!t.material){R(`PropertyBinding: Can not bind to material as node does not have a material.`,this);return}if(!t.material.map){R(`PropertyBinding: Can not bind to material.map as node.material does not have a map.`,this);return}t=t.material.map;break;default:if(t[r]===void 0){R(`PropertyBinding: Can not bind to objectName of node undefined.`,this);return}t=t[r]}if(e!==void 0){if(t[e]===void 0){R(`PropertyBinding: Trying to bind to objectIndex of objectName, but is undefined.`,this,t);return}t=t[e]}}let o=t[i];if(o===void 0){R(`PropertyBinding: Trying to update property for track: `+n.nodeName+`.`+i+` but it wasn't found.`,t);return}let s=this.Versioning.None;this.targetObject=t,t.isMaterial===!0?s=this.Versioning.NeedsUpdate:t.isObject3D===!0&&(s=this.Versioning.MatrixWorldNeedsUpdate);let c=this.BindingType.Direct;if(a!==void 0){if(i===`morphTargetInfluences`){if(!t.geometry){R(`PropertyBinding: Can not bind to morphTargetInfluences because node does not have a geometry.`,this);return}if(!t.geometry.morphAttributes){R(`PropertyBinding: Can not bind to morphTargetInfluences because node does not have a geometry.morphAttributes.`,this);return}t.morphTargetDictionary[a]!==void 0&&(a=t.morphTargetDictionary[a])}c=this.BindingType.ArrayElement,this.resolvedProperty=o,this.propertyIndex=a}else o.fromArray!==void 0&&o.toArray!==void 0?(c=this.BindingType.HasFromToArray,this.resolvedProperty=o):Array.isArray(o)?(c=this.BindingType.EntireArray,this.resolvedProperty=o):this.propertyName=i;this.getValue=this.GetterByBindingType[c],this.setValue=this.SetterByBindingTypeAndVersioning[c][s]}unbind(){this.node=null,this.getValue=this._getValue_unbound,this.setValue=this._setValue_unbound}};po.Composite=fo,po.prototype.BindingType={Direct:0,EntireArray:1,ArrayElement:2,HasFromToArray:3},po.prototype.Versioning={None:0,NeedsUpdate:1,MatrixWorldNeedsUpdate:2},po.prototype.GetterByBindingType=[po.prototype._getValue_direct,po.prototype._getValue_array,po.prototype._getValue_arrayElement,po.prototype._getValue_toArray],po.prototype.SetterByBindingTypeAndVersioning=[[po.prototype._setValue_direct,po.prototype._setValue_direct_setNeedsUpdate,po.prototype._setValue_direct_setMatrixWorldNeedsUpdate],[po.prototype._setValue_array,po.prototype._setValue_array_setNeedsUpdate,po.prototype._setValue_array_setMatrixWorldNeedsUpdate],[po.prototype._setValue_arrayElement,po.prototype._setValue_arrayElement_setNeedsUpdate,po.prototype._setValue_arrayElement_setMatrixWorldNeedsUpdate],[po.prototype._setValue_fromArray,po.prototype._setValue_fromArray_setNeedsUpdate,po.prototype._setValue_fromArray_setMatrixWorldNeedsUpdate]];var mo=new nn,ho=class{constructor(e,t,n=0,r=1/0){this.ray=new ui(e,t),this.near=n,this.far=r,this.camera=null,this.layers=new mn,this.params={Mesh:{},Line:{threshold:1},LOD:{},Points:{threshold:1},Sprite:{}}}set(e,t){this.ray.set(e,t)}setFromCamera(e,t){t.isPerspectiveCamera?(this.ray.origin.setFromMatrixPosition(t.matrixWorld),this.ray.direction.set(e.x,e.y,.5).unproject(t).sub(this.ray.origin).normalize(),this.camera=t):t.isOrthographicCamera?(this.ray.origin.set(e.x,e.y,t.projectionMatrix.elements[14]).unproject(t),this.ray.direction.set(0,0,-1).transformDirection(t.matrixWorld),this.camera=t):R(`Raycaster: Unsupported camera type: `+t.type)}setFromXRController(e){return mo.identity().extractRotation(e.matrixWorld),this.ray.origin.setFromMatrixPosition(e.matrixWorld),this.ray.direction.set(0,0,-1).applyMatrix4(mo),this}intersectObject(e,t=!0,n=[]){return _o(e,this,n,t),n.sort(go),n}intersectObjects(e,t=!0,n=[]){for(let r=0,i=e.length;r<i;r++)_o(e[r],this,n,t);return n.sort(go),n}};function go(e,t){return e.distance-t.distance}function _o(e,t,n,r){let i=!0;if(e.layers.test(t.layers)&&e.raycast(t,n)===!1&&(i=!1),i===!0&&r===!0){let r=e.children;for(let e=0,i=r.length;e<i;e++)_o(r[e],t,n,!0)}}var vo=class{constructor(e=1,t=0,n=0){this.radius=e,this.phi=t,this.theta=n}set(e,t,n){return this.radius=e,this.phi=t,this.theta=n,this}copy(e){return this.radius=e.radius,this.phi=e.phi,this.theta=e.theta,this}makeSafe(){let e=1e-6;return this.phi=z(this.phi,e,Math.PI-e),this}setFromVector3(e){return this.setFromCartesianCoords(e.x,e.y,e.z)}setFromCartesianCoords(e,t,n){return this.radius=Math.sqrt(e*e+t*t+n*n),this.radius===0?(this.theta=0,this.phi=0):(this.theta=Math.atan2(e,n),this.phi=Math.acos(z(t/this.radius,-1,1))),this}clone(){return new this.constructor().copy(this)}};(class{static{this.prototype.isMatrix2=!0}constructor(e,t,n,r){this.elements=[1,0,0,1],e!==void 0&&this.set(e,t,n,r)}identity(){return this.set(1,0,0,1),this}fromArray(e,t=0){for(let n=0;n<4;n++)this.elements[n]=e[n+t];return this}set(e,t,n,r){let i=this.elements;return i[0]=e,i[2]=t,i[1]=n,i[3]=r,this}});var yo=class extends at{constructor(e,t=null){super(),this.object=e,this.domElement=t,this.enabled=!0,this.state=-1,this.keys={},this.mouseButtons={LEFT:null,MIDDLE:null,RIGHT:null},this.touches={ONE:null,TWO:null}}connect(e){this.domElement!==null&&this.disconnect(),this.domElement=e}disconnect(){}dispose(){}update(){}};function bo(e,t,n,r){let i=xo(r);switch(n){case w:return e*t;case k:case A:return e*t/i.components*i.byteLength;case ee:case te:return e*t*2/i.components*i.byteLength;case T:return e*t*3/i.components*i.byteLength;case E:case ne:return e*t*4/i.components*i.byteLength;case j:case re:return Math.floor((e+3)/4)*Math.floor((t+3)/4)*8;case M:case ie:return Math.floor((e+3)/4)*Math.floor((t+3)/4)*16;case oe:case ce:return Math.max(e,16)*Math.max(t,8)/4;case ae:case se:return Math.max(e,8)*Math.max(t,8)/2;case le:case ue:case de:case fe:return Math.floor((e+3)/4)*Math.floor((t+3)/4)*8;case N:case pe:case me:case he:return Math.floor((e+3)/4)*Math.floor((t+3)/4)*16;case ge:return Math.floor((e+4)/5)*Math.floor((t+3)/4)*16;case _e:return Math.floor((e+4)/5)*Math.floor((t+4)/5)*16;case ve:return Math.floor((e+5)/6)*Math.floor((t+4)/5)*16;case ye:return Math.floor((e+5)/6)*Math.floor((t+5)/6)*16;case be:return Math.floor((e+7)/8)*Math.floor((t+4)/5)*16;case xe:return Math.floor((e+7)/8)*Math.floor((t+5)/6)*16;case Se:return Math.floor((e+7)/8)*Math.floor((t+7)/8)*16;case Ce:return Math.floor((e+9)/10)*Math.floor((t+4)/5)*16;case we:return Math.floor((e+9)/10)*Math.floor((t+5)/6)*16;case Te:return Math.floor((e+9)/10)*Math.floor((t+7)/8)*16;case Ee:return Math.floor((e+9)/10)*Math.floor((t+9)/10)*16;case De:return Math.floor((e+11)/12)*Math.floor((t+9)/10)*16;case Oe:return Math.floor((e+11)/12)*Math.floor((t+11)/12)*16;case ke:case Ae:case je:return Math.ceil(e/4)*Math.ceil(t/4)*16;case Me:case Ne:return Math.ceil(e/4)*Math.ceil(t/4)*8;case Pe:case Fe:return Math.ceil(e/4)*Math.ceil(t/4)*16}throw Error(`Unable to determine texture byte length for ${n} format.`)}function xo(e){switch(e){case d:case f:return{byteLength:1,components:1};case m:case p:case v:return{byteLength:2,components:1};case y:case b:return{byteLength:2,components:4};case g:case h:case _:return{byteLength:4,components:1};case S:case C:return{byteLength:4,components:3}}throw Error(`THREE.TextureUtils: Unknown texture type ${e}.`)}typeof __THREE_DEVTOOLS__<`u`&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent(`register`,{detail:{revision:`187`}})),typeof window<`u`&&(window.__THREE__?L(`WARNING: Multiple instances of Three.js being imported.`):window.__THREE__=`187`);function So(){let e=null,t=!1,n=null,r=null;function i(t,a){r=e.requestAnimationFrame(i),n(t,a)}return{start:function(){t!==!0&&n!==null&&e!==null&&(r=e.requestAnimationFrame(i),t=!0)},stop:function(){e!==null&&e.cancelAnimationFrame(r),t=!1},setAnimationLoop:function(e){n=e},setContext:function(t){e=t}}}function Co(e){let t=new WeakMap;function n(t,n){let r=t.array,i=t.usage,a=r.byteLength,o=e.createBuffer();e.bindBuffer(n,o),e.bufferData(n,r,i),t.onUploadCallback();let s;if(r instanceof Float32Array)s=e.FLOAT;else if(typeof Float16Array<`u`&&r instanceof Float16Array)s=e.HALF_FLOAT;else if(r instanceof Uint16Array)s=t.isFloat16BufferAttribute?e.HALF_FLOAT:e.UNSIGNED_SHORT;else if(r instanceof Int16Array)s=e.SHORT;else if(r instanceof Uint32Array)s=e.UNSIGNED_INT;else if(r instanceof Int32Array)s=e.INT;else if(r instanceof Int8Array)s=e.BYTE;else if(r instanceof Uint8Array)s=e.UNSIGNED_BYTE;else if(r instanceof Uint8ClampedArray)s=e.UNSIGNED_BYTE;else throw Error(`THREE.WebGLAttributes: Unsupported buffer data format: `+r);return{buffer:o,type:s,bytesPerElement:r.BYTES_PER_ELEMENT,version:t.version,size:a}}function r(t,n,r){let i=n.array,a=n.updateRanges;if(e.bindBuffer(r,t),a.length===0)e.bufferSubData(r,0,i);else{a.sort((e,t)=>e.start-t.start);let t=0;for(let e=1;e<a.length;e++){let n=a[t],r=a[e];r.start<=n.start+n.count+1?n.count=Math.max(n.count,r.start+r.count-n.start):(++t,a[t]=r)}a.length=t+1;for(let t=0,n=a.length;t<n;t++){let n=a[t];e.bufferSubData(r,n.start*i.BYTES_PER_ELEMENT,i,n.start,n.count)}n.clearUpdateRanges()}n.onUploadCallback()}function i(e){return e.isInterleavedBufferAttribute&&(e=e.data),t.get(e)}function a(n){n.isInterleavedBufferAttribute&&(n=n.data);let r=t.get(n);r&&(e.deleteBuffer(r.buffer),t.delete(n))}function o(e,i){if(e.isInterleavedBufferAttribute&&(e=e.data),e.isGLBufferAttribute){let n=t.get(e);(!n||n.version<e.version)&&t.set(e,{buffer:e.buffer,type:e.type,bytesPerElement:e.elementSize,version:e.version});return}let a=t.get(e);if(a===void 0)t.set(e,n(e,i));else if(a.version<e.version){if(a.size!==e.array.byteLength)throw Error(`THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.`);r(a.buffer,e,i),a.version=e.version}}return{get:i,remove:a,update:o}}var W={alphahash_fragment:`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,alphahash_pars_fragment:`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,alphamap_fragment:`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,alphamap_pars_fragment:`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,alphatest_fragment:`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,alphatest_pars_fragment:`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,aomap_fragment:`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	reflectedLight.indirectDiffuse *= ambientOcclusion;
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		reflectedLight.indirectSpecular *= computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
	#endif
#endif`,aomap_pars_fragment:`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,batching_pars_vertex:`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec4 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 );
	}
#endif`,batching_vertex:`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,begin_vertex:`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,beginnormal_vertex:`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,bsdfs:`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,iridescence_fragment:`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,bumpmap_pars_fragment:`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,clipping_planes_fragment:`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,clipping_planes_pars_fragment:`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,clipping_planes_pars_vertex:`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,clipping_planes_vertex:`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,color_fragment:`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#endif`,color_pars_fragment:`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#endif`,color_pars_vertex:`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec4 vColor;
#endif`,color_vertex:`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec4( 1.0 );
#endif
#ifdef USE_COLOR_ALPHA
	vColor *= color;
#elif defined( USE_COLOR )
	vColor.rgb *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.rgb *= instanceColor.rgb;
#endif
#ifdef USE_BATCHING_COLOR
	vColor *= getBatchingColor( getIndirectIndex( gl_DrawID ) );
#endif`,common:`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
#define inverseTransformDirection transformDirectionByInverseViewMatrix
vec3 transformNormalByInverseViewMatrix( in vec3 normal, in mat4 viewMatrix ) {
	return normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz );
}
vec3 transformDirectionByInverseViewMatrix( in vec3 dir, in mat4 viewMatrix ) {
	return normalize( ( vec4( dir, 0.0 ) * viewMatrix ).xyz );
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,defaultnormal_vertex:`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
#endif`,displacementmap_pars_vertex:`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,displacementmap_vertex:`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,emissivemap_fragment:`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,emissivemap_pars_fragment:`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,colorspace_fragment:`gl_FragColor = linearToOutputTexel( gl_FragColor );`,colorspace_pars_fragment:`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,envmap_fragment:`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = transformNormalByInverseViewMatrix( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * reflectVec );
		#ifdef ENVMAP_BLENDING_MULTIPLY
			outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
		#elif defined( ENVMAP_BLENDING_MIX )
			outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
		#elif defined( ENVMAP_BLENDING_ADD )
			outgoingLight += envColor.xyz * specularStrength * reflectivity;
		#endif
	#endif
#endif`,envmap_common_pars_fragment:`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform mat3 envMapRotation;
	uniform samplerCube envMap;
	#ifdef ENVMAP_TYPE_PMREM
		float roughnessToMip( const in float roughness ) {
			float r = clamp( roughness, 0.0, 1.0 );
			return ENVMAP_MAX_LOD * r * ( 2.0 - r );
		}
	#endif
#endif`,envmap_pars_fragment:`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,envmap_pars_vertex:`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,envmap_physical_pars_fragment:`#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_PMREM
			vec3 worldNormal = transformNormalByInverseViewMatrix( normal, viewMatrix );
			vec4 envMapColor = textureLod( envMap, envMapRotation * worldNormal, ENVMAP_MAX_LOD );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_PMREM
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, pow4( roughness ) ) );
			reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );
			vec4 envMapColor = textureLod( envMap, envMapRotation * reflectVec, roughnessToMip( roughness ) );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_RETROREFLECTION
		vec3 getIBLRetroRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
			#ifdef ENVMAP_TYPE_PMREM
				vec3 retroVec = normalize( mix( viewDir, normal, pow4( roughness ) ) );
				retroVec = transformDirectionByInverseViewMatrix( retroVec, viewMatrix );
				vec4 envMapColor = textureLod( envMap, envMapRotation * retroVec, roughnessToMip( roughness ) );
				return envMapColor.rgb * envMapIntensity;
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_PMREM
				vec3 bentNormal = cross( bitangent, viewDir );
				bentNormal = normalize( cross( bentNormal, bitangent ) );
				bentNormal = normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
				return getIBLRadiance( viewDir, bentNormal, roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
		#ifdef USE_RETROREFLECTION
			vec3 getIBLAnisotropyRetroRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
				#ifdef ENVMAP_TYPE_PMREM
					vec3 bentNormal = cross( bitangent, viewDir );
					bentNormal = normalize( cross( bentNormal, bitangent ) );
					bentNormal = normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
					return getIBLRetroRadiance( viewDir, bentNormal, roughness );
				#else
					return vec3( 0.0 );
				#endif
			}
		#endif
	#endif
#endif`,envmap_vertex:`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = transformNormalByInverseViewMatrix( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,fog_vertex:`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,fog_pars_vertex:`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,fog_fragment:`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,fog_pars_fragment:`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,gradientmap_pars_fragment:`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( texture2D( gradientMap, coord ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,lightmap_pars_fragment:`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,lights_lambert_fragment:`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,lights_lambert_pars_fragment:`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,lights_pars_begin:`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
#if defined( USE_LIGHT_PROBES )
	uniform vec3 lightProbe[ 9 ];
#endif
vec3 shGetIrradianceAt( in vec3 normal, in vec3 shCoefficients[ 9 ] ) {
	float x = normal.x, y = normal.y, z = normal.z;
	vec3 result = shCoefficients[ 0 ] * 0.886227;
	result += shCoefficients[ 1 ] * 2.0 * 0.511664 * y;
	result += shCoefficients[ 2 ] * 2.0 * 0.511664 * z;
	result += shCoefficients[ 3 ] * 2.0 * 0.511664 * x;
	result += shCoefficients[ 4 ] * 2.0 * 0.429043 * x * y;
	result += shCoefficients[ 5 ] * 2.0 * 0.429043 * y * z;
	result += shCoefficients[ 6 ] * ( 0.743125 * z * z - 0.247708 );
	result += shCoefficients[ 7 ] * 2.0 * 0.429043 * x * z;
	result += shCoefficients[ 8 ] * 0.429043 * ( x * x - y * y );
	return result;
}
vec3 getLightProbeIrradiance( const in vec3 lightProbe[ 9 ], const in vec3 normal ) {
	vec3 worldNormal = transformNormalByInverseViewMatrix( normal, viewMatrix );
	vec3 irradiance = shGetIrradianceAt( worldNormal, lightProbe );
	return irradiance;
}
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_SUN_LIGHTS > 0
	struct SunLight {
		vec3 direction;
		vec3 color;
	};
	uniform SunLight sunLights[ NUM_SUN_LIGHTS ];
	void getSunLightInfo( const in SunLight sunLight, out IncidentLight light ) {
		light.color = sunLight.color;
		light.direction = sunLight.direction;
		light.visible = true;
	}
#endif
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
#endif
#include <lightprobes_pars_fragment>`,lights_toon_fragment:`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,lights_toon_pars_fragment:`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,lights_phong_fragment:`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,lights_phong_pars_fragment:`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,lights_physical_fragment:`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.diffuseContribution = diffuseColor.rgb * ( 1.0 - metalnessFactor );
material.metalness = metalnessFactor;
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.045 );
material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef USE_DIFFUSE_ROUGHNESS
	float diffuseRoughnessFactor = diffuseRoughness;
	#ifdef USE_DIFFUSE_ROUGHNESSMAP
		diffuseRoughnessFactor *= texture2D( diffuseRoughnessMap, vDiffuseRoughnessMapUv ).r;
	#endif
	material.diffuseRoughness = saturate( diffuseRoughnessFactor );
#endif
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor;
	material.specularColorBlended = mix( material.specularColor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = vec3( 0.04 );
	material.specularColorBlended = mix( material.specularColor, diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.045 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_RETROREFLECTION
	material.retroreflectivity = retroreflectivity;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.0001, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,lights_physical_pars_fragment:`uniform sampler2D dfgLUT;
struct PhysicalMaterial {
	vec3 diffuseColor;
	vec3 diffuseContribution;
	vec3 specularColor;
	vec3 specularColorBlended;
	float roughness;
	float metalness;
	float specularF90;
	float dispersion;
	vec2 dfg;
	vec3 multiScatteringCompensation;
	#ifdef USE_DIFFUSE_ROUGHNESS
		float diffuseRoughness;
	#endif
	#ifdef USE_RETROREFLECTION
		float retroreflectivity;
	#endif
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0Dielectric;
		vec3 iridescenceF0Metallic;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
#ifdef USE_DIFFUSE_ROUGHNESS
	const float EON_EPSILON = 1e-7;
	float FON_DirectionalAlbedo( const in float mu, const in float roughness, const in float A ) {
		float muComp = 1.0 - mu;
		float gOverPi = muComp * ( 0.0571085289 + muComp * ( 0.491881867 + muComp * ( - 0.332181442 + muComp * 0.0714429953 ) ) );
		return A * ( 1.0 + roughness * gOverPi );
	}
	vec3 BRDF_EON( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 diffuseColor, const in float roughness ) {
		vec3 rho = saturate( diffuseColor );
		if ( roughness <= EON_EPSILON ) return BRDF_Lambert( rho );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float s = dot( lightDir, viewDir ) - dotNL * dotNV;
		float sOverT = ( s > 0.0 ) ? s / max( max( dotNL, dotNV ), EON_EPSILON ) : s;
		float A = 1.0 / ( 1.0 + ( 0.5 - 2.0 / ( 3.0 * PI ) ) * roughness );
		vec3 singleScatter = rho * RECIPROCAL_PI * A * ( 1.0 + roughness * sOverT );
		float averageAlbedo = A * ( 1.0 + ( 2.0 / 3.0 - 28.0 / ( 15.0 * PI ) ) * roughness );
		float albedoV = FON_DirectionalAlbedo( dotNV, roughness, A );
		float albedoL = FON_DirectionalAlbedo( dotNL, roughness, A );
		vec3 rhoMultiScatter = rho * rho * averageAlbedo / max( vec3( EON_EPSILON ), vec3( 1.0 ) - rho * ( 1.0 - averageAlbedo ) );
		vec3 multiScatter = rhoMultiScatter * RECIPROCAL_PI
			* max( EON_EPSILON, 1.0 - albedoV )
			* max( EON_EPSILON, 1.0 - albedoL )
			/ max( EON_EPSILON, 1.0 - averageAlbedo );
		return singleScatter + multiScatter;
	}
	vec3 EON_DirectionalAlbedo( const in vec3 diffuseColor, const in float roughness, const in float dotNV ) {
		vec3 rho = saturate( diffuseColor );
		if ( roughness <= EON_EPSILON ) return rho;
		float A = 1.0 / ( 1.0 + ( 0.5 - 2.0 / ( 3.0 * PI ) ) * roughness );
		float directionalAlbedo = FON_DirectionalAlbedo( dotNV, roughness, A );
		float averageAlbedo = A * ( 1.0 + ( 2.0 / 3.0 - 28.0 / ( 15.0 * PI ) ) * roughness );
		vec3 rhoMultiScatter = rho * rho * averageAlbedo / max( vec3( EON_EPSILON ), vec3( 1.0 ) - rho * ( 1.0 - averageAlbedo ) );
		return rho * directionalAlbedo + rhoMultiScatter * ( 1.0 - directionalAlbedo );
	}
#endif
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		return 0.5 / max( gv + gl, EPSILON );
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = max( material.clearcoatRoughness, 0.045 );
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColorBlended;
	float f90 = material.specularF90;
	float roughness = max( material.roughness, 0.045 );
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float alphaT = max( material.alphaT, alpha );
		float V = V_GGX_SmithCorrelated_Anisotropic( alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transpose( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float rInv = 1.0 / ( roughness + 0.1 );
	float a = -1.9362 + 1.0678 * roughness + 0.4573 * r2 - 0.8469 * rInv;
	float b = -0.6014 + 0.5538 * roughness - 0.4670 * r2 - 0.1255 * rInv;
	float DG = exp( a * dotNV + b );
	return saturate( DG );
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 fab = texture2D( dfgLUT, vec2( roughness, dotNV ) ).rg;
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec2 fab, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec2 fab, const in vec3 specularColor, const in float specularF90, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = texture2D( ltc_1, uv );
		vec4 t2 = texture2D( ltc_2, uv );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColorBlended * t2.x + ( material.specularF90 - material.specularColorBlended ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseContribution * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
		#ifdef USE_CLEARCOAT
			vec3 Ncc = geometryClearcoatNormal;
			vec2 uvClearcoat = LTC_Uv( Ncc, viewDir, material.clearcoatRoughness );
			vec4 t1Clearcoat = texture2D( ltc_1, uvClearcoat );
			vec4 t2Clearcoat = texture2D( ltc_2, uvClearcoat );
			mat3 mInvClearcoat = mat3(
				vec3( t1Clearcoat.x, 0, t1Clearcoat.y ),
				vec3(             0, 1,             0 ),
				vec3( t1Clearcoat.z, 0, t1Clearcoat.w )
			);
			vec3 fresnelClearcoat = material.clearcoatF0 * t2Clearcoat.x + ( material.clearcoatF90 - material.clearcoatF0 ) * t2Clearcoat.y;
			clearcoatSpecularDirect += lightColor * fresnelClearcoat * LTC_Evaluate( Ncc, viewDir, position, mInvClearcoat, rectCoords );
		#endif
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
 
 		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
 
 		float sheenAlbedoV = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
 		float sheenAlbedoL = IBLSheenBRDF( geometryNormal, directLight.direction, material.sheenRoughness );
 
 		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * max( sheenAlbedoV, sheenAlbedoL );
 
 		irradiance *= sheenEnergyComp;
 
 	#endif
	vec3 specularBRDF = BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );
	#ifdef USE_RETROREFLECTION
		vec3 retroViewDir = reflect( - geometryViewDir, geometryNormal );
		vec3 retroSpecularBRDF = BRDF_GGX( directLight.direction, retroViewDir, geometryNormal, material );
		specularBRDF = mix( specularBRDF, retroSpecularBRDF, saturate( material.retroreflectivity ) );
	#endif
	reflectedLight.directSpecular += irradiance * specularBRDF * material.multiScatteringCompensation;
	vec3 halfDir = normalize( directLight.direction + geometryViewDir );
	float dotVH = saturate( dot( geometryViewDir, halfDir ) );
	vec3 F = F_Schlick( material.specularColor, material.specularF90, dotVH );
	#ifdef USE_RETROREFLECTION
		vec3 retroHalfDir = normalize( directLight.direction + retroViewDir );
		float dotRetroVH = saturate( dot( retroViewDir, retroHalfDir ) );
		vec3 retroF = F_Schlick( material.specularColor, material.specularF90, dotRetroVH );
		F = mix( F, retroF, saturate( material.retroreflectivity ) );
	#endif
	#ifdef USE_DIFFUSE_ROUGHNESS
		vec3 diffuseBRDF = BRDF_EON( directLight.direction, geometryViewDir, geometryNormal, material.diffuseColor, material.diffuseRoughness ) * ( 1.0 - material.metalness );
	#else
		vec3 diffuseBRDF = BRDF_Lambert( material.diffuseContribution );
	#endif
	reflectedLight.directDiffuse += irradiance * diffuseBRDF * ( 1.0 - F );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 singleScattering = vec3( 0.0 );
	vec3 multiScattering = vec3( 0.0 );
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( material.dfg, material.specularColor, material.specularF90, material.iridescence, material.iridescenceF0Dielectric, singleScattering, multiScattering );
	#else
		computeMultiscattering( material.dfg, material.specularColor, material.specularF90, singleScattering, multiScattering );
	#endif
	#ifdef USE_DIFFUSE_ROUGHNESS
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		vec3 diffuseAlbedo = EON_DirectionalAlbedo( material.diffuseColor, material.diffuseRoughness, dotNV ) * ( 1.0 - material.metalness );
		vec3 diffuse = irradiance * RECIPROCAL_PI * diffuseAlbedo * ( 1.0 - singleScattering - multiScattering );
	#else
		vec3 diffuse = irradiance * BRDF_Lambert( material.diffuseContribution ) * ( 1.0 - singleScattering - multiScattering );
	#endif
	#ifdef USE_SHEEN
		float sheenAlbedo = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
		sheenSpecularIndirect += irradiance * material.sheenColor * sheenAlbedo * RECIPROCAL_PI;
		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * sheenAlbedo;
		diffuse *= sheenEnergyComp;
	#endif
	reflectedLight.indirectDiffuse += diffuse;
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 irradiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularIndirect += irradiance * material.sheenColor * IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness ) * RECIPROCAL_PI;
 	#endif
	vec3 singleScatteringDielectric = vec3( 0.0 );
	vec3 multiScatteringDielectric = vec3( 0.0 );
	vec3 singleScatteringMetallic = vec3( 0.0 );
	vec3 multiScatteringMetallic = vec3( 0.0 );
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( material.dfg, material.specularColor, material.specularF90, material.iridescence, material.iridescenceF0Dielectric, singleScatteringDielectric, multiScatteringDielectric );
		computeMultiscatteringIridescence( material.dfg, material.diffuseColor, material.specularF90, material.iridescence, material.iridescenceF0Metallic, singleScatteringMetallic, multiScatteringMetallic );
	#else
		computeMultiscattering( material.dfg, material.specularColor, material.specularF90, singleScatteringDielectric, multiScatteringDielectric );
		computeMultiscattering( material.dfg, material.diffuseColor, material.specularF90, singleScatteringMetallic, multiScatteringMetallic );
	#endif
	vec3 singleScattering = mix( singleScatteringDielectric, singleScatteringMetallic, material.metalness );
	vec3 multiScattering = mix( multiScatteringDielectric, multiScatteringMetallic, material.metalness );
	vec3 totalScatteringDielectric = singleScatteringDielectric + multiScatteringDielectric;
	#ifdef USE_DIFFUSE_ROUGHNESS
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		vec3 diffuse = EON_DirectionalAlbedo( material.diffuseColor, material.diffuseRoughness, dotNV ) * ( 1.0 - material.metalness ) * ( 1.0 - totalScatteringDielectric );
	#else
		vec3 diffuse = material.diffuseContribution * ( 1.0 - totalScatteringDielectric );
	#endif
	vec3 cosineWeightedIrradiance = irradiance * RECIPROCAL_PI;
	vec3 indirectSpecular = radiance * singleScattering;
	indirectSpecular += multiScattering * cosineWeightedIrradiance;
	vec3 indirectDiffuse = diffuse * cosineWeightedIrradiance;
	#ifdef USE_SHEEN
		float sheenAlbedo = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * sheenAlbedo;
		indirectSpecular *= sheenEnergyComp;
		indirectDiffuse *= sheenEnergyComp;
	#endif
	reflectedLight.indirectSpecular += indirectSpecular;
	reflectedLight.indirectDiffuse += indirectDiffuse;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}`,lights_fragment_begin:`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		vec3 iridescenceFresnelDielectric = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		vec3 iridescenceFresnelMetallic = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.diffuseColor );
		material.iridescenceFresnel = mix( iridescenceFresnelDielectric, iridescenceFresnelMetallic, material.metalness );
		material.iridescenceF0Dielectric = Schlick_to_F0( iridescenceFresnelDielectric, 1.0, dotNVi );
		material.iridescenceF0Metallic = Schlick_to_F0( iridescenceFresnelMetallic, 1.0, dotNVi );
	}
#endif
#ifdef STANDARD
	float dotNVms = saturate( dot( geometryNormal, geometryViewDir ) );
	material.dfg = texture2D( dfgLUT, vec2( material.roughness, dotNVms ) ).rg;
	#if ( NUM_SUN_LIGHTS > 0 || NUM_DIR_LIGHTS > 0 || NUM_POINT_LIGHTS > 0 || NUM_SPOT_LIGHTS > 0 )
		float EssMs = material.dfg.x + material.dfg.y;
		material.multiScatteringCompensation = 1.0 + material.specularColorBlended * ( 1.0 / EssMs - 1.0 );
	#endif
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS ) && ( defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_BASIC ) )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SUN_LIGHTS > 0 ) && defined( RE_Direct )
	SunLight sunLight;
	#if defined( USE_SHADOWMAP ) && NUM_SUN_LIGHT_SHADOWS > 0
	SunLightShadow sunLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SUN_LIGHTS; i ++ ) {
		sunLight = sunLights[ i ];
		getSunLightInfo( sunLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SUN_LIGHT_SHADOWS )
		sunLightShadow = sunLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getSunShadow( sunShadowMap[ i ], sunLightShadow, UNROLLED_LOOP_INDEX ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 iblIrradiance = vec3( 0.0 );
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if defined( USE_LIGHT_PROBES )
		irradiance += getLightProbeIrradiance( lightProbe, geometryNormal );
	#endif
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_LIGHT_PROBE_GRIDS > 0
		vec3 probeWorldPos = ( ( vec4( geometryPosition, 1.0 ) - viewMatrix[ 3 ] ) * viewMatrix ).xyz;
		vec3 probeWorldNormal = transformNormalByInverseViewMatrix( geometryNormal, viewMatrix );
		int probeGrid = - 1;
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_LIGHT_PROBE_GRIDS; i ++ ) {
			if ( isInsideLightProbeGrid( probeWorldPos, probeWorldNormal, probesMin[ i ], probesMax[ i ], probesResolution[ i ] ) ) probeGrid = UNROLLED_LOOP_INDEX;
		}
		#pragma unroll_loop_end
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_LIGHT_PROBE_GRIDS; i ++ ) {
			if ( probeGrid == UNROLLED_LOOP_INDEX ) irradiance += getLightProbeGridIrradiance( probesSH[ i ], probesMin[ i ], probesMax[ i ], probesResolution[ i ], probeWorldPos, probeWorldNormal );
		}
		#pragma unroll_loop_end
	#endif
#endif
#if defined( RE_IndirectSpecular )
	vec3 radiance = vec3( 0.0 );
	vec3 clearcoatRadiance = vec3( 0.0 );
#endif`,lights_fragment_maps:`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( ENVMAP_TYPE_PMREM )
		#if defined( STANDARD ) || defined( LAMBERT ) || defined( PHONG )
			iblIrradiance += getIBLIrradiance( geometryNormal );
		#endif
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		vec3 iblRadiance = getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		vec3 iblRadiance = getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_RETROREFLECTION
		#ifdef USE_ANISOTROPY
			vec3 retroIBLRadiance = getIBLAnisotropyRetroRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
		#else
			vec3 retroIBLRadiance = getIBLRetroRadiance( geometryViewDir, geometryNormal, material.roughness );
		#endif
		iblRadiance = mix( iblRadiance, retroIBLRadiance, saturate( material.retroreflectivity ) );
	#endif
	radiance += iblRadiance;
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,lights_fragment_end:`#if defined( RE_IndirectDiffuse )
	#if defined( LAMBERT ) || defined( PHONG )
		irradiance += iblIrradiance;
	#endif
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, iblIrradiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,lightprobes_pars_fragment:`#if NUM_LIGHT_PROBE_GRIDS > 0
uniform highp sampler3D probesSH[ NUM_LIGHT_PROBE_GRIDS ];
uniform vec3 probesMin[ NUM_LIGHT_PROBE_GRIDS ];
uniform vec3 probesMax[ NUM_LIGHT_PROBE_GRIDS ];
uniform vec3 probesResolution[ NUM_LIGHT_PROBE_GRIDS ];
bool isInsideLightProbeGrid( vec3 worldPos, vec3 worldNormal, vec3 probesMin, vec3 probesMax, vec3 probesResolution ) {
	vec3 spacing = ( probesMax - probesMin ) / probesResolution;
	vec3 samplePos = worldPos + worldNormal * spacing * 0.5;
	vec3 margin = spacing * 0.01;
	return all( greaterThanEqual( samplePos, probesMin - margin ) ) && all( lessThanEqual( samplePos, probesMax + margin ) );
}
vec3 getLightProbeGridIrradiance( highp sampler3D probesSH, vec3 probesMin, vec3 probesMax, vec3 probesResolution, vec3 worldPos, vec3 worldNormal ) {
	vec3 res = probesResolution;
	vec3 gridRange = probesMax - probesMin;
	vec3 probeSpacing = gridRange / res;
	vec3 samplePos = worldPos + worldNormal * probeSpacing * 0.5;
	vec3 uvw = clamp( ( samplePos - probesMin ) / gridRange, 0.5 / res, 1.0 - 0.5 / res );
	float nz          = res.z;
	float paddedSlices = nz + 2.0;
	float atlasDepth  = 7.0 * paddedSlices;
	float uvZBase     = uvw.z * nz + 1.0;
	vec4 s0 = texture( probesSH, vec3( uvw.xy, ( uvZBase                       ) / atlasDepth ) );
	vec4 s1 = texture( probesSH, vec3( uvw.xy, ( uvZBase +       paddedSlices   ) / atlasDepth ) );
	vec4 s2 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 2.0 * paddedSlices   ) / atlasDepth ) );
	vec4 s3 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 3.0 * paddedSlices   ) / atlasDepth ) );
	vec4 s4 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 4.0 * paddedSlices   ) / atlasDepth ) );
	vec4 s5 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 5.0 * paddedSlices   ) / atlasDepth ) );
	vec4 s6 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 6.0 * paddedSlices   ) / atlasDepth ) );
	vec3 c0 = s0.xyz;
	vec3 c1 = vec3( s0.w, s1.xy );
	vec3 c2 = vec3( s1.zw, s2.x );
	vec3 c3 = s2.yzw;
	vec3 c4 = s3.xyz;
	vec3 c5 = vec3( s3.w, s4.xy );
	vec3 c6 = vec3( s4.zw, s5.x );
	vec3 c7 = s5.yzw;
	vec3 c8 = s6.xyz;
	float x = worldNormal.x, y = worldNormal.y, z = worldNormal.z;
	vec3 result = c0 * 0.886227;
	result += c1 * 2.0 * 0.511664 * y;
	result += c2 * 2.0 * 0.511664 * z;
	result += c3 * 2.0 * 0.511664 * x;
	result += c4 * 2.0 * 0.429043 * x * y;
	result += c5 * 2.0 * 0.429043 * y * z;
	result += c6 * ( 0.743125 * z * z - 0.247708 );
	result += c7 * 2.0 * 0.429043 * x * z;
	result += c8 * 0.429043 * ( x * x - y * y );
	return max( result, vec3( 0.0 ) );
}
#endif`,logdepthbuf_fragment:`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,logdepthbuf_pars_fragment:`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,logdepthbuf_pars_vertex:`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,logdepthbuf_vertex:`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,map_fragment:`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,map_pars_fragment:`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,map_particle_fragment:`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,map_particle_pars_fragment:`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,metalnessmap_fragment:`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,metalnessmap_pars_fragment:`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,morphinstance_vertex:`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,morphcolor_vertex:`#if defined( USE_MORPHCOLORS )
	#if defined( USE_COLOR_ALPHA )
		vColor *= morphTargetBaseInfluence;
	#elif defined( USE_COLOR )
		vColor.rgb *= morphTargetBaseInfluence;
	#endif
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor.rgb += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,morphnormal_vertex:`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,morphtarget_pars_vertex:`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,morphtarget_vertex:`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,normal_fragment_begin:`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#ifdef DOUBLE_SIDED
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#ifdef DOUBLE_SIDED
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,normal_fragment_maps:`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#if defined( USE_PACKED_NORMALMAP )
		mapN = vec3( mapN.xy, sqrt( saturate( 1.0 - dot( mapN.xy, mapN.xy ) ) ) );
	#endif
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,normal_pars_fragment:`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,normal_pars_vertex:`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,normal_vertex:`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
		#ifdef FLIP_SIDED
			vBitangent = - vBitangent;
		#endif
	#endif
#endif`,normalmap_pars_fragment:`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,clearcoat_normal_fragment_begin:`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,clearcoat_normal_fragment_maps:`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,clearcoat_pars_fragment:`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,iridescence_pars_fragment:`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,opaque_fragment:`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,packing:`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	#ifdef USE_REVERSED_DEPTH_BUFFER
	
		return depth * ( far - near ) - far;
	#else
		return depth * ( near - far ) - near;
	#endif
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	
	#ifdef USE_REVERSED_DEPTH_BUFFER
		return ( near * far ) / ( ( near - far ) * depth - near );
	#else
		return ( near * far ) / ( ( far - near ) * depth - far );
	#endif
}`,premultiplied_alpha_fragment:`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,project_vertex:`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,dithering_fragment:`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,dithering_pars_fragment:`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,roughnessmap_fragment:`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,roughnessmap_pars_fragment:`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,shadowmap_pars_fragment:`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_SUN_LIGHT_SHADOWS > 0
		#define SUN_LIGHT_CASCADES 2
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow sunShadowMap[ NUM_SUN_LIGHT_SHADOWS ];
		#else
			uniform sampler2D sunShadowMap[ NUM_SUN_LIGHT_SHADOWS ];
		#endif
		uniform mat4 sunShadowMatrix[ NUM_SUN_LIGHT_SHADOWS * SUN_LIGHT_CASCADES ];
		uniform vec4 sunShadowCascade[ NUM_SUN_LIGHT_SHADOWS * SUN_LIGHT_CASCADES ];
		varying vec4 vSunShadowWorldPosition;
		varying vec3 vSunShadowWorldNormal;
		struct SunLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SunLightShadow sunLightShadows[ NUM_SUN_LIGHT_SHADOWS ];
	#endif
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		#else
			uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		#endif
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		#else
			uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		#endif
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform samplerCubeShadow pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		#elif defined( SHADOWMAP_TYPE_BASIC )
			uniform samplerCube pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		#endif
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	#if defined( SHADOWMAP_TYPE_PCF )
		float interleavedGradientNoise( vec2 position ) {
			return fract( 52.9829189 * fract( dot( position, vec2( 0.06711056, 0.00583715 ) ) ) );
		}
		vec2 vogelDiskSample( int sampleIndex, int samplesCount, float phi ) {
			const float goldenAngle = 2.399963229728653;
			float r = sqrt( ( float( sampleIndex ) + 0.5 ) / float( samplesCount ) );
			float theta = float( sampleIndex ) * goldenAngle + phi;
			return vec2( cos( theta ), sin( theta ) ) * r;
		}
	#endif
	#if defined( SHADOWMAP_TYPE_PCF )
		float getShadow( sampler2DShadow shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
				vec2 radius = shadowRadius * texelSize;
				float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
				shadow = (
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 0, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 1, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 2, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 3, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 4, 5, phi ) * radius, shadowCoord.z ) )
				) * 0.2;
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#elif defined( SHADOWMAP_TYPE_VSM )
		float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				vec2 distribution = texture2D( shadowMap, shadowCoord.xy ).rg;
				float mean = distribution.x;
				float variance = distribution.y * distribution.y;
				#ifdef USE_REVERSED_DEPTH_BUFFER
					float hard_shadow = step( mean, shadowCoord.z );
				#else
					float hard_shadow = step( shadowCoord.z, mean );
				#endif
				
				if ( hard_shadow == 1.0 ) {
					shadow = 1.0;
				} else {
					variance = max( variance, 0.0000001 );
					float d = shadowCoord.z - mean;
					float p_max = variance / ( variance + d * d );
					p_max = clamp( ( p_max - 0.3 ) / 0.65, 0.0, 1.0 );
					shadow = max( hard_shadow, p_max );
				}
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#else
		float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				float depth = texture2D( shadowMap, shadowCoord.xy ).r;
				#ifdef USE_REVERSED_DEPTH_BUFFER
					shadow = step( depth, shadowCoord.z );
				#else
					shadow = step( shadowCoord.z, depth );
				#endif
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#endif
	#if NUM_SUN_LIGHT_SHADOWS > 0
		float getSunShadow(
			#if defined( SHADOWMAP_TYPE_PCF )
				sampler2DShadow shadowMap,
			#else
				sampler2D shadowMap,
			#endif
			SunLightShadow sunLightShadow,
			int shadowIndex
		) {
			vec4 shadowWorldPosition = vec4( vSunShadowWorldPosition.xyz + vSunShadowWorldNormal * sunLightShadow.shadowNormalBias, 1.0 );
			float viewDepth = vSunShadowWorldPosition.w;
			int cascadeOffset = shadowIndex * SUN_LIGHT_CASCADES;
			float shadow = 1.0;
			for ( int i = SUN_LIGHT_CASCADES - 1; i >= 0; i -- ) {
				vec4 cascade = sunShadowCascade[ cascadeOffset + i ];
				if ( viewDepth >= cascade.x && viewDepth < cascade.y ) {
					float cascadeShadow = getShadow(
						shadowMap,
						sunLightShadow.shadowMapSize,
						sunLightShadow.shadowIntensity,
						sunLightShadow.shadowBias,
						sunLightShadow.shadowRadius,
						sunShadowMatrix[ cascadeOffset + i ] * shadowWorldPosition
					);
					shadow = mix( cascadeShadow, shadow, smoothstep( cascade.z, cascade.y, viewDepth ) );
				}
			}
			return shadow;
		}
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	#if defined( SHADOWMAP_TYPE_PCF )
	float getPointShadow( samplerCubeShadow shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		vec3 bd3D = normalize( lightToPosition );
		vec3 absVec = abs( lightToPosition );
		float viewSpaceZ = max( max( absVec.x, absVec.y ), absVec.z );
		if ( viewSpaceZ - shadowCameraFar <= 0.0 && viewSpaceZ - shadowCameraNear >= 0.0 ) {
			float lightDistance = length( lightToPosition );
			float depthRange = shadowCameraFar - shadowCameraNear;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				float depthA = - shadowCameraNear / depthRange - shadowBias;
				float depthB = shadowCameraNear * shadowCameraFar / ( depthRange * lightDistance );
			#else
				float depthA = shadowCameraFar / depthRange + shadowBias;
				float depthB = - shadowCameraNear * shadowCameraFar / ( depthRange * lightDistance );
			#endif
			float texelSize = shadowRadius / shadowMapSize.x;
			vec3 absDir = abs( bd3D );
			vec3 tangent = absDir.x > absDir.z ? vec3( 0.0, 1.0, 0.0 ) : vec3( 1.0, 0.0, 0.0 );
			tangent = normalize( cross( bd3D, tangent ) );
			vec3 bitangent = cross( bd3D, tangent );
			float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
			shadow = 0.0;
			for ( int i = 0; i < 5; i ++ ) {
				vec2 offset = vogelDiskSample( i, 5, phi );
				vec3 direction = bd3D + ( tangent * offset.x + bitangent * offset.y ) * texelSize;
				vec3 absDirection = abs( direction );
				float dp = depthA + depthB / max( max( absDirection.x, absDirection.y ), absDirection.z );
				shadow += texture( shadowMap, vec4( direction, dp ) );
			}
			shadow *= 0.2;
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	#elif defined( SHADOWMAP_TYPE_BASIC )
	float getPointShadow( samplerCube shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		vec3 absVec = abs( lightToPosition );
		float viewSpaceZ = max( max( absVec.x, absVec.y ), absVec.z );
		if ( viewSpaceZ - shadowCameraFar <= 0.0 && viewSpaceZ - shadowCameraNear >= 0.0 ) {
			float dp = ( shadowCameraFar * ( viewSpaceZ - shadowCameraNear ) ) / ( viewSpaceZ * ( shadowCameraFar - shadowCameraNear ) );
			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			float depth = textureCube( shadowMap, bd3D ).r;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				depth = 1.0 - depth;
			#endif
			shadow = step( dp, depth );
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	#endif
	#endif
#endif`,shadowmap_pars_vertex:`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_SUN_LIGHT_SHADOWS > 0
		varying vec4 vSunShadowWorldPosition;
		varying vec3 vSunShadowWorldNormal;
	#endif
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,shadowmap_vertex:`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_SUN_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	#ifdef HAS_NORMAL
		vec3 shadowWorldNormal = transformNormalByInverseViewMatrix( transformedNormal, viewMatrix );
	#else
		vec3 shadowWorldNormal = vec3( 0.0 );
	#endif
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_SUN_LIGHT_SHADOWS > 0
		vSunShadowWorldPosition = vec4( worldPosition.xyz, - mvPosition.z );
		vSunShadowWorldNormal = shadowWorldNormal;
	#endif
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,shadowmask_pars_fragment:`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_SUN_LIGHT_SHADOWS > 0
	SunLightShadow sunLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SUN_LIGHT_SHADOWS; i ++ ) {
		sunLight = sunLightShadows[ i ];
		shadow *= receiveShadow ? getSunShadow( sunShadowMap[ i ], sunLight, UNROLLED_LOOP_INDEX ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0 && ( defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_BASIC ) )
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,skinbase_vertex:`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,skinning_pars_vertex:`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,skinning_vertex:`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,skinnormal_vertex:`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,specularmap_fragment:`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,specularmap_pars_fragment:`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,tonemapping_fragment:`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,tonemapping_pars_fragment:`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,transmission_fragment:`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = transformNormalByInverseViewMatrix( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseContribution, material.specularColorBlended, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,transmission_pars_fragment:`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		#else
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,uv_pars_fragment:`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_DIFFUSE_ROUGHNESSMAP
	varying vec2 vDiffuseRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,uv_pars_vertex:`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_DIFFUSE_ROUGHNESSMAP
	uniform mat3 diffuseRoughnessMapTransform;
	varying vec2 vDiffuseRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,uv_vertex:`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DIFFUSE_ROUGHNESSMAP
	vDiffuseRoughnessMapUv = ( diffuseRoughnessMapTransform * vec3( DIFFUSE_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,worldpos_vertex:`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`,background_vert:`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,background_frag:`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,backgroundCube_vert:`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,backgroundCube_frag:`uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <envmap_common_pars_fragment>
void main() {
	#ifdef ENVMAP_TYPE_PMREM
		vec4 texColor = textureLod( envMap, backgroundRotation * vWorldDirection, roughnessToMip( backgroundBlurriness ) );
	#else
		vec4 texColor = textureCube( envMap, backgroundRotation * vWorldDirection );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,cube_vert:`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,cube_frag:`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,depth_vert:`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,depth_frag:`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	#ifdef USE_REVERSED_DEPTH_BUFFER
		float fragCoordZ = vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ];
	#else
		float fragCoordZ = 0.5 * vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ] + 0.5;
	#endif
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,distance_vert:`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,distance_frag:`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = vec4( dist, 0.0, 0.0, 1.0 );
}`,equirect_vert:`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,equirect_frag:`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,linedashed_vert:`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,linedashed_frag:`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,meshbasic_vert:`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,meshbasic_frag:`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,meshlambert_vert:`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,meshlambert_frag:`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,meshmatcap_vert:`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,meshmatcap_frag:`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,meshnormal_vert:`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,meshnormal_frag:`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( normalize( normal ) * 0.5 + 0.5, diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,meshphong_vert:`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,meshphong_frag:`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,meshphysical_vert:`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,meshphysical_frag:`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DIFFUSE_ROUGHNESS
	uniform float diffuseRoughness;
	#ifdef USE_DIFFUSE_ROUGHNESSMAP
		uniform sampler2D diffuseRoughnessMap;
	#endif
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_RETROREFLECTION
	uniform float retroreflectivity;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
 
		outgoingLight = outgoingLight + sheenSpecularDirect + sheenSpecularIndirect;
 
 	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,meshtoon_vert:`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,meshtoon_frag:`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,points_vert:`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,points_frag:`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,shadow_vert:`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,shadow_frag:`uniform vec3 color;
uniform float opacity;
#include <common>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,sprite_vert:`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,sprite_frag:`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`},G={common:{diffuse:{value:new U(0xffffff)},opacity:{value:1},map:{value:null},mapTransform:{value:new H},alphaMap:{value:null},alphaMapTransform:{value:new H},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new H}},envmap:{envMap:{value:null},envMapRotation:{value:new H},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98},dfgLUT:{value:null}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new H}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new H}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new H},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new H},normalScale:{value:new B(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new H},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new H}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new H}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new H}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new U(0xffffff)}},lights:{ambientLightColor:{value:[]},lightProbe:{value:[]},sunLights:{value:[],properties:{direction:{},color:{}}},sunLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},sunShadowMatrix:{value:[]},sunShadowCascade:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null},probesSH:{value:[]},probesMin:{value:[]},probesMax:{value:[]},probesResolution:{value:[]}},points:{diffuse:{value:new U(0xffffff)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new H},alphaTest:{value:0},uvTransform:{value:new H}},sprite:{diffuse:{value:new U(0xffffff)},opacity:{value:1},center:{value:new B(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new H},alphaMap:{value:null},alphaMapTransform:{value:new H},alphaTest:{value:0}}},wo={basic:{uniforms:la([G.common,G.specularmap,G.envmap,G.aomap,G.lightmap,G.fog]),vertexShader:W.meshbasic_vert,fragmentShader:W.meshbasic_frag},lambert:{uniforms:la([G.common,G.specularmap,G.envmap,G.aomap,G.lightmap,G.emissivemap,G.bumpmap,G.normalmap,G.displacementmap,G.fog,G.lights,{emissive:{value:new U(0)},envMapIntensity:{value:1}}]),vertexShader:W.meshlambert_vert,fragmentShader:W.meshlambert_frag},phong:{uniforms:la([G.common,G.specularmap,G.envmap,G.aomap,G.lightmap,G.emissivemap,G.bumpmap,G.normalmap,G.displacementmap,G.fog,G.lights,{emissive:{value:new U(0)},specular:{value:new U(1118481)},shininess:{value:30},envMapIntensity:{value:1}}]),vertexShader:W.meshphong_vert,fragmentShader:W.meshphong_frag},standard:{uniforms:la([G.common,G.envmap,G.aomap,G.lightmap,G.emissivemap,G.bumpmap,G.normalmap,G.displacementmap,G.roughnessmap,G.metalnessmap,G.fog,G.lights,{emissive:{value:new U(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:W.meshphysical_vert,fragmentShader:W.meshphysical_frag},toon:{uniforms:la([G.common,G.aomap,G.lightmap,G.emissivemap,G.bumpmap,G.normalmap,G.displacementmap,G.gradientmap,G.fog,G.lights,{emissive:{value:new U(0)}}]),vertexShader:W.meshtoon_vert,fragmentShader:W.meshtoon_frag},matcap:{uniforms:la([G.common,G.bumpmap,G.normalmap,G.displacementmap,G.fog,{matcap:{value:null}}]),vertexShader:W.meshmatcap_vert,fragmentShader:W.meshmatcap_frag},points:{uniforms:la([G.points,G.fog]),vertexShader:W.points_vert,fragmentShader:W.points_frag},dashed:{uniforms:la([G.common,G.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:W.linedashed_vert,fragmentShader:W.linedashed_frag},depth:{uniforms:la([G.common,G.displacementmap]),vertexShader:W.depth_vert,fragmentShader:W.depth_frag},normal:{uniforms:la([G.common,G.bumpmap,G.normalmap,G.displacementmap,{opacity:{value:1}}]),vertexShader:W.meshnormal_vert,fragmentShader:W.meshnormal_frag},sprite:{uniforms:la([G.sprite,G.fog]),vertexShader:W.sprite_vert,fragmentShader:W.sprite_frag},background:{uniforms:{uvTransform:{value:new H},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:W.background_vert,fragmentShader:W.background_frag},backgroundCube:{uniforms:{envMap:{value:null},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new H}},vertexShader:W.backgroundCube_vert,fragmentShader:W.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:W.cube_vert,fragmentShader:W.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:W.equirect_vert,fragmentShader:W.equirect_frag},distance:{uniforms:la([G.common,G.displacementmap,{referencePosition:{value:new V},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:W.distance_vert,fragmentShader:W.distance_frag},shadow:{uniforms:la([G.lights,G.fog,{color:{value:new U(0)},opacity:{value:1}}]),vertexShader:W.shadow_vert,fragmentShader:W.shadow_frag}};wo.physical={uniforms:la([wo.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new H},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new H},clearcoatNormalScale:{value:new B(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new H},diffuseRoughness:{value:0},diffuseRoughnessMap:{value:null},diffuseRoughnessMapTransform:{value:new H},dispersion:{value:0},retroreflectivity:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new H},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new H},sheen:{value:0},sheenColor:{value:new U(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new H},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new H},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new H},transmissionSamplerSize:{value:new B},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new H},attenuationDistance:{value:0},attenuationColor:{value:new U(0)},specularColor:{value:new U(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new H},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new H},anisotropyVector:{value:new B},anisotropyMap:{value:null},anisotropyMapTransform:{value:new H}}]),vertexShader:W.meshphysical_vert,fragmentShader:W.meshphysical_frag};var To={r:0,b:0,g:0},Eo=new nn,Do=new H;Do.set(-1,0,0,0,1,0,0,0,1);function Oo(e,t,n,r,i,a){let o=new U(0),s=i===!0?0:1,c,l,u=null,d=0,f=null;function p(e){let n=e.isScene===!0?e.background:null;if(n&&n.isTexture){let r=e.backgroundBlurriness>0;n=t.get(n,r)}return n}function m(t){let r=!1,i=p(t);i===null?g(o,s):i&&i.isColor&&(g(i,1),r=!0);let c=e.xr.getEnvironmentBlendMode();c===`additive`?n.buffers.color.setClear(0,0,0,1,a):c===`alpha-blend`&&n.buffers.color.setClear(0,0,0,0,a),(e.autoClear||r)&&(n.buffers.depth.setTest(!0),n.buffers.depth.setMask(!0),n.buffers.color.setMask(!0),e.clear(e.autoClearColor,e.autoClearDepth,e.autoClearStencil))}function h(t,n){let i=p(n);i&&i.isCubeTexture?(l===void 0&&(l=new Ci(new ia(1,1,1),new ga({name:`BackgroundCubeMaterial`,uniforms:ca(wo.backgroundCube.uniforms),vertexShader:wo.backgroundCube.vertexShader,fragmentShader:wo.backgroundCube.fragmentShader,side:1,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),l.geometry.deleteAttribute(`normal`),l.geometry.deleteAttribute(`uv`),l.onBeforeRender=function(e,t,n){this.matrixWorld.copyPosition(n.matrixWorld)},Object.defineProperty(l.material,"envMap",{get:function(){return this.uniforms.envMap.value}}),r.update(l)),l.material.uniforms.envMap.value=i,l.material.uniforms.backgroundBlurriness.value=n.backgroundBlurriness,l.material.uniforms.backgroundIntensity.value=n.backgroundIntensity,l.material.uniforms.backgroundRotation.value.setFromMatrix4(Eo.makeRotationFromEuler(n.backgroundRotation)).transpose(),i.isRenderTargetTexture===!1&&l.material.uniforms.backgroundRotation.value.premultiply(Do),l.material.toneMapped=Bt.getTransfer(i.colorSpace)!==We,(u!==i||d!==i.version||f!==e.toneMapping)&&(l.material.needsUpdate=!0,u=i,d=i.version,f=e.toneMapping),l.layers.enableAll(),t.unshift(l,l.geometry,l.material,0,0,null)):i&&i.isTexture&&(c===void 0&&(c=new Ci(new oa(2,2),new ga({name:`BackgroundMaterial`,uniforms:ca(wo.background.uniforms),vertexShader:wo.background.vertexShader,fragmentShader:wo.background.fragmentShader,side:0,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),c.geometry.deleteAttribute(`normal`),Object.defineProperty(c.material,"map",{get:function(){return this.uniforms.t2D.value}}),r.update(c)),c.material.uniforms.t2D.value=i,c.material.uniforms.backgroundIntensity.value=n.backgroundIntensity,c.material.toneMapped=Bt.getTransfer(i.colorSpace)!==We,i.matrixAutoUpdate===!0&&i.updateMatrix(),c.material.uniforms.uvTransform.value.copy(i.matrix),(u!==i||d!==i.version||f!==e.toneMapping)&&(c.material.needsUpdate=!0,u=i,d=i.version,f=e.toneMapping),c.layers.enableAll(),t.unshift(c,c.geometry,c.material,0,0,null))}function g(t,r){t.getRGB(To,fa(e)),n.buffers.color.setClear(To.r,To.g,To.b,r,a)}function _(){l!==void 0&&(l.geometry.dispose(),l.material.dispose(),l=void 0),c!==void 0&&(c.geometry.dispose(),c.material.dispose(),c=void 0)}return{getClearColor:function(){return o},setClearColor:function(e,t=1){o.set(e),s=t,g(o,s)},getClearAlpha:function(){return s},setClearAlpha:function(e){s=e,g(o,s)},render:m,addToRenderList:h,dispose:_}}function ko(e,t){let n=e.getParameter(e.MAX_VERTEX_ATTRIBS),r={},i=f(null),a=i,o=!1;function s(n,r,i,s,c){let u=!1,f=d(n,s,i,r);a!==f&&(a=f,l(a.object)),u=p(n,s,i,c),u&&m(n,s,i,c),c!==null&&t.update(c,e.ELEMENT_ARRAY_BUFFER),(u||o)&&(o=!1,b(n,r,i,s),c!==null&&e.bindBuffer(e.ELEMENT_ARRAY_BUFFER,t.get(c).buffer))}function c(){return e.createVertexArray()}function l(t){return e.bindVertexArray(t)}function u(t){return e.deleteVertexArray(t)}function d(e,t,n,i){let a=i.wireframe===!0,o=r[t.id];o===void 0&&(o={},r[t.id]=o);let s=e.isInstancedMesh===!0?e.id:0,l=o[s];l===void 0&&(l={},o[s]=l);let u=l[n.id];u===void 0&&(u={},l[n.id]=u);let d=u[a];return d===void 0&&(d=f(c()),u[a]=d),d}function f(e){let t=[],r=[],i=[];for(let e=0;e<n;e++)t[e]=0,r[e]=0,i[e]=0;return{geometry:null,program:null,wireframe:!1,newAttributes:t,enabledAttributes:r,attributeDivisors:i,object:e,attributes:{},index:null}}function p(e,t,n,r){let i=a.attributes,o=t.attributes,s=0,c=n.getAttributes();for(let t in c)if(c[t].location>=0){let n=i[t],r=o[t];if(r===void 0&&(t===`instanceMatrix`&&e.instanceMatrix&&(r=e.instanceMatrix),t===`instanceColor`&&e.instanceColor&&(r=e.instanceColor)),n===void 0||n.attribute!==r||r&&n.data!==r.data)return!0;s++}return a.attributesNum!==s||a.index!==r}function m(e,t,n,r){let i={},o=t.attributes,s=0,c=n.getAttributes();for(let t in c)if(c[t].location>=0){let n=o[t];n===void 0&&(t===`instanceMatrix`&&e.instanceMatrix&&(n=e.instanceMatrix),t===`instanceColor`&&e.instanceColor&&(n=e.instanceColor));let r={};r.attribute=n,n&&n.data&&(r.data=n.data),i[t]=r,s++}a.attributes=i,a.attributesNum=s,a.index=r}function h(){let e=a.newAttributes;for(let t=0,n=e.length;t<n;t++)e[t]=0}function g(e){_(e,0)}function _(t,n){let r=a.newAttributes,i=a.enabledAttributes,o=a.attributeDivisors;r[t]=1,i[t]===0&&(e.enableVertexAttribArray(t),i[t]=1),o[t]!==n&&(e.vertexAttribDivisor(t,n),o[t]=n)}function v(){let t=a.newAttributes,n=a.enabledAttributes;for(let r=0,i=n.length;r<i;r++)n[r]!==t[r]&&(e.disableVertexAttribArray(r),n[r]=0)}function y(t,n,r,i,a,o,s){s===!0?e.vertexAttribIPointer(t,n,r,a,o):e.vertexAttribPointer(t,n,r,i,a,o)}function b(n,r,i,a){h();let o=a.attributes,s=i.getAttributes(),c=r.defaultAttributeValues;for(let r in s){let i=s[r];if(i.location>=0){let s=o[r];if(s===void 0&&(r===`instanceMatrix`&&n.instanceMatrix&&(s=n.instanceMatrix),r===`instanceColor`&&n.instanceColor&&(s=n.instanceColor)),s!==void 0){let r=s.normalized,o=s.itemSize,c=t.get(s);if(c===void 0)continue;let l=c.buffer,u=c.type,d=c.bytesPerElement,f=u===e.INT||u===e.UNSIGNED_INT||s.gpuType===1013;if(s.isInterleavedBufferAttribute){let t=s.data,c=t.isInterleavedBuffer===!0?t.stride:t.itemSize,p=s.offset;if(t.isInstancedInterleavedBuffer||t.isInstancedBufferAttribute){for(let e=0;e<i.locationSize;e++)_(i.location+e,t.meshPerAttribute);n.isInstancedMesh!==!0&&a._maxInstanceCount===void 0&&(a._maxInstanceCount=t.meshPerAttribute*t.count)}else for(let e=0;e<i.locationSize;e++)g(i.location+e);e.bindBuffer(e.ARRAY_BUFFER,l);for(let e=0;e<i.locationSize;e++)y(i.location+e,o/i.locationSize,u,r,c*d,(p+o/i.locationSize*e)*d,f)}else{if(s.isInstancedBufferAttribute){for(let e=0;e<i.locationSize;e++)_(i.location+e,s.meshPerAttribute);n.isInstancedMesh!==!0&&a._maxInstanceCount===void 0&&(a._maxInstanceCount=s.meshPerAttribute*s.count)}else for(let e=0;e<i.locationSize;e++)g(i.location+e);e.bindBuffer(e.ARRAY_BUFFER,l);for(let e=0;e<i.locationSize;e++)y(i.location+e,o/i.locationSize,u,r,o*d,o/i.locationSize*e*d,f)}}else if(c!==void 0){let t=c[r];if(t!==void 0)switch(t.length){case 2:e.vertexAttrib2fv(i.location,t);break;case 3:e.vertexAttrib3fv(i.location,t);break;case 4:e.vertexAttrib4fv(i.location,t);break;default:e.vertexAttrib1fv(i.location,t)}}}}v()}function x(){T();for(let e in r){let t=r[e];for(let e in t){let n=t[e];for(let e in n){let t=n[e];for(let e in t)u(t[e].object),delete t[e];delete n[e]}}delete r[e]}}function S(e){if(r[e.id]===void 0)return;let t=r[e.id];for(let e in t){let n=t[e];for(let e in n){let t=n[e];for(let e in t)u(t[e].object),delete t[e];delete n[e]}}delete r[e.id]}function C(e){for(let t in r){let n=r[t];for(let t in n){let r=n[t];if(r[e.id]===void 0)continue;let i=r[e.id];for(let e in i)u(i[e].object),delete i[e];delete r[e.id]}}}function w(e){for(let t in r){let n=r[t],i=e.isInstancedMesh===!0?e.id:0,a=n[i];if(a!==void 0){for(let e in a){let t=a[e];for(let e in t)u(t[e].object),delete t[e];delete a[e]}delete n[i],Object.keys(n).length===0&&delete r[t]}}}function T(){E(),o=!0,a!==i&&(a=i,l(a.object))}function E(){i.geometry=null,i.program=null,i.wireframe=!1}return{setup:s,reset:T,resetDefaultState:E,dispose:x,releaseStatesOfGeometry:S,releaseStatesOfObject:w,releaseStatesOfProgram:C,initAttributes:h,enableAttribute:g,disableUnusedAttributes:v}}function Ao(e,t,n){let r;this.setMode=function(e){r=e},this.render=function(t,i){e.drawArrays(r,t,i),n.update(i,r,1)},this.renderInstances=function(t,i,a){a!==0&&(e.drawArraysInstanced(r,t,i,a),n.update(i,r,a))},this.renderMultiDraw=function(e,i,a){if(a===0)return;t.get(`WEBGL_multi_draw`).multiDrawArraysWEBGL(r,e,0,i,0,a);let o=0;for(let e=0;e<a;e++)o+=i[e];n.update(o,r,1)}}function jo(e,t,n,r){let i;function a(){if(i!==void 0)return i;if(t.has(`EXT_texture_filter_anisotropic`)===!0){let n=t.get(`EXT_texture_filter_anisotropic`);i=e.getParameter(n.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else i=0;return i}function o(t){return t===1023||r.convert(t)===e.getParameter(e.IMPLEMENTATION_COLOR_READ_FORMAT)}function s(n){let i=n===1016&&(t.has(`EXT_color_buffer_half_float`)||t.has(`EXT_color_buffer_float`));return!(n!==1009&&n!==1015&&!i&&r.convert(n)!==e.getParameter(e.IMPLEMENTATION_COLOR_READ_TYPE))}function c(t){if(t===`highp`){if(e.getShaderPrecisionFormat(e.VERTEX_SHADER,e.HIGH_FLOAT).precision>0&&e.getShaderPrecisionFormat(e.FRAGMENT_SHADER,e.HIGH_FLOAT).precision>0)return`highp`;t=`mediump`}return t===`mediump`&&e.getShaderPrecisionFormat(e.VERTEX_SHADER,e.MEDIUM_FLOAT).precision>0&&e.getShaderPrecisionFormat(e.FRAGMENT_SHADER,e.MEDIUM_FLOAT).precision>0?`mediump`:`lowp`}let l=n.precision===void 0?`highp`:n.precision,u=c(l);u!==l&&(L(`WebGLRenderer:`,l,`not supported, using`,u,`instead.`),l=u);let d=n.reversedDepthBuffer===!0&&t.has(`EXT_clip_control`),f=n.logarithmicDepthBuffer===!0&&d===!1;n.reversedDepthBuffer===!0&&d===!1&&L(`WebGLRenderer: Unable to use reversed depth buffer due to missing EXT_clip_control extension. Fallback to default depth buffer.`),n.logarithmicDepthBuffer===!0&&d===!0&&L(`WebGLRenderer: Logarithmic depth buffer is ignored when reversed depth buffer is enabled.`);let p=e.getParameter(e.MAX_TEXTURE_IMAGE_UNITS),m=e.getParameter(e.MAX_VERTEX_TEXTURE_IMAGE_UNITS),h=e.getParameter(e.MAX_TEXTURE_SIZE),g=e.getParameter(e.MAX_CUBE_MAP_TEXTURE_SIZE),_=e.getParameter(e.MAX_VERTEX_ATTRIBS),v=e.getParameter(e.MAX_VERTEX_UNIFORM_VECTORS),y=e.getParameter(e.MAX_VARYING_VECTORS),b=e.getParameter(e.MAX_FRAGMENT_UNIFORM_VECTORS),x=e.getParameter(e.MAX_SAMPLES),S=e.getParameter(e.SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:a,getMaxPrecision:c,textureFormatReadable:o,textureTypeReadable:s,precision:l,logarithmicDepthBuffer:f,reversedDepthBuffer:d,maxTextures:p,maxVertexTextures:m,maxTextureSize:h,maxCubemapSize:g,maxAttributes:_,maxVertexUniforms:v,maxVaryings:y,maxFragmentUniforms:b,maxSamples:x,samples:S}}function Mo(e){let t=this,n=null,r=0,i=!1,a=!1,o=new Vr,s=new H,c={value:null,needsUpdate:!1};this.uniform=c,this.numPlanes=0,this.numIntersection=0,this.init=function(e,t){let n=e.length!==0||t||r!==0||i;return i=t,r=e.length,n},this.beginShadows=function(){a=!0,u(null)},this.endShadows=function(){a=!1},this.setGlobalState=function(e,t){n=u(e,t,0)},this.setState=function(t,o,s){let d=t.clippingPlanes,f=t.clipIntersection,p=t.clipShadows,m=e.get(t);if(!i||d===null||d.length===0||a&&!p)a?u(null):l();else{let e=a?0:r,t=e*4,i=m.clippingState||null;c.value=i,i=u(d,o,t,s);for(let e=0;e!==t;++e)i[e]=n[e];m.clippingState=i,this.numIntersection=f?this.numPlanes:0,this.numPlanes+=e}};function l(){c.value!==n&&(c.value=n,c.needsUpdate=r>0),t.numPlanes=r,t.numIntersection=0}function u(e,n,r,i){let a=e===null?0:e.length,l=null;if(a!==0){if(l=c.value,i!==!0||l===null){let t=r+a*4,i=n.matrixWorldInverse;s.getNormalMatrix(i),(l===null||l.length<t)&&(l=new Float32Array(t));for(let t=0,n=r;t!==a;++t,n+=4)o.copy(e[t]).applyMatrix4(i,s),o.normal.toArray(l,n),l[n+3]=o.constant}c.value=l,c.needsUpdate=!0}return t.numPlanes=a,t.numIntersection=0,l}}var No=class extends $t{constructor(e=1,t={}){super(e,e,t),this.isWebGLCubeRenderTarget=!0;let n={width:e,height:e,depth:1},r=[n,n,n,n,n,n];this.texture=new $i(r),this._setTextureOptions(t),this.texture.isRenderTargetTexture=!0}fromEquirectangularTexture(e,t){this.texture.type=t.type,this.texture.colorSpace=t.colorSpace,this.texture.generateMipmaps=t.generateMipmaps,this.texture.minFilter=t.minFilter,this.texture.magFilter=t.magFilter;let n={uniforms:{tEquirect:{value:null}},vertexShader:`

				varying vec3 vWorldDirection;

				vec3 transformDirection( in vec3 dir, in mat4 matrix ) {

					return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );

				}

				void main() {

					vWorldDirection = transformDirection( position, modelMatrix );

					#include <begin_vertex>
					#include <project_vertex>

				}
			`,fragmentShader:`

				uniform sampler2D tEquirect;

				varying vec3 vWorldDirection;

				#include <common>

				void main() {

					vec3 direction = normalize( vWorldDirection );

					vec2 sampleUV = equirectUv( direction );

					gl_FragColor = texture2D( tEquirect, sampleUV );

				}
			`},r=new ia(5,5,5),i=new ga({name:`CubemapFromEquirect`,uniforms:ca(n.uniforms),vertexShader:n.vertexShader,fragmentShader:n.fragmentShader,side:1,blending:0});i.uniforms.tEquirect.value=t;let a=new Ci(r,i),o=t.minFilter;return t.minFilter===1008&&(t.minFilter=c),new Za(1,10,this).update(e,a),t.minFilter=o,a.geometry.dispose(),a.material.dispose(),this}clear(e,t=!0,n=!0,r=!0){let i=e.getRenderTarget();for(let i=0;i<6;i++)e.setRenderTarget(this,i),e.clear(t,n,r);e.setRenderTarget(i)}},Po=256,Fo=3,Io=20,Lo=256,Ro=16,zo=3,Bo=new V,Vo=new U,Ho=class e{constructor(e){this._renderer=e,this._cubeSize=0,this._sourceTarget=null,this._cubeCamera=new Za(1,10,null),this._boxMesh=new Ci(new ia(5,5,5),null),this._cubemapMaterial=null,this._equirectMaterial=null,this._blurMaterial=null,this._ggxMaterial=null,this._integrationMaterial=null}fromScene(e,t=0,n=.1,r=100,i={}){let{size:a=256,position:o=Bo}=i,s=this._renderer;this._setSize(a);let c=this._allocateTarget(),l=this._getSourceTarget(!0);t>0&&(l.texture.mipmapsAutoUpdate=!1);let u=s.autoClear,d=s.autoClearColor,f=s.autoClearDepth,p=s.autoClearStencil,m=e.background;s.autoClear=!0,s.autoClearColor=!0,s.autoClearDepth=!0,s.autoClearStencil=!0,m===null&&(e.background=s.getClearColor(Vo));let h=new Za(n,r,l);return h.position.copy(o),h.update(s,e),s.autoClear=u,s.autoClearColor=d,s.autoClearDepth=f,s.autoClearStencil=p,e.background=m,t>0&&(l.texture.mipmapsAutoUpdate=!0,this._blur(c,t)),this._applyPMREM(c),c}fromEquirectangular(e,t=null){return this._fromTexture(e,t)}fromCubemap(e,t=null){return this._fromTexture(e,t)}compileCubemapShader(){this._cubemapMaterial===null&&(this._cubemapMaterial=Yo(),this._compileMaterial(this._cubemapMaterial))}compileEquirectangularShader(){this._equirectMaterial===null&&(this._equirectMaterial=Jo(),this._compileMaterial(this._equirectMaterial))}dispose(){this._sourceTarget!==null&&this._sourceTarget.dispose(),this._cubemapMaterial!==null&&this._cubemapMaterial.dispose(),this._equirectMaterial!==null&&this._equirectMaterial.dispose(),this._blurMaterial!==null&&this._blurMaterial.dispose(),this._ggxMaterial!==null&&this._ggxMaterial.dispose(),this._integrationMaterial!==null&&this._integrationMaterial.dispose(),this._boxMesh.geometry.dispose()}static lodToRoughness(e,t){return t>0?1-Math.sqrt(1-e/t):0}_setSize(e){this._cubeSize=Math.max(Po,Dt(e))}_fromTexture(e,t){e.mapping===301||e.mapping===302?this._setSize(e.image.length===0?Po:e.image[0].width||e.image[0].image.width):this._setSize(e.image.width/4);let n=t||this._allocateTarget();return this._textureToCubemap(e),this._applyPMREM(n),n}_allocateTarget(){let e=this._cubeSize,t=Uo(e,!1,!1),n=Math.log2(e)-Fo;for(let r=0;r<=n;r++)t.texture.mipmaps.push({width:e>>r,height:e>>r});return t.texture.name=`PMREM`,t.texture.isPMREMTexture=!0,t}_getSourceTarget(e=!1){let t=this._cubeSize,n=this._sourceTarget;return(n===null||n.width!==t||e&&n.depthBuffer===!1)&&(n!==null&&n.dispose(),this._sourceTarget=Uo(t,!0,e)),this._sourceTarget}_compileMaterial(e){this._boxMesh.material=e,this._renderer.compile(this._boxMesh,this._cubeCamera.children[0])}_renderCube(e,t,n){let r=this._boxMesh,i=this._cubeCamera;r.material=n,i.renderTarget=e,i.activeMipmapLevel=t;let a=e.width>>t;e.viewport.set(0,0,a,a),i.update(this._renderer,r),e.viewport.set(0,0,e.width,e.height)}_textureToCubemap(e){let t;e.mapping===301||e.mapping===302?(this._cubemapMaterial===null&&(this._cubemapMaterial=Yo()),t=this._cubemapMaterial,t.uniforms.flipEnvMap.value=e.isRenderTargetTexture===!1?-1:1):(this._equirectMaterial===null&&(this._equirectMaterial=Jo()),t=this._equirectMaterial),t.uniforms.envMap.value=e,this._renderCube(this._getSourceTarget(),0,t)}_applyPMREM(t){this._ggxMaterial===null&&(this._ggxMaterial=Go(),this._integrationMaterial=Ko());let n=this._cubeSize,r=t.texture.mipmaps.length-1,i=this._ggxMaterial.uniforms;i.envMap.value=this._sourceTarget.texture;let a=this._integrationMaterial.uniforms;a.envMap.value=this._sourceTarget.texture,a.sourceLod.value=Math.log2(n/Ro);for(let o=0;o<=r;o++){let s=e.lodToRoughness(o,r);if(o>r-zo)a.roughness.value=s,this._renderCube(t,o,this._integrationMaterial);else{let e=s>0?Math.log2(n)+.5*Math.log2(6/(Lo*s**4))+.5:0;i.roughness.value=s,i.lodBias.value=e,this._renderCube(t,o,this._ggxMaterial)}}}_blur(e,t){this._blurMaterial===null&&(this._blurMaterial=qo());let n=this._blurMaterial,r=n.uniforms,i=this._sourceTarget;r.sigma.value=Math.min(t,Math.PI)/Math.SQRT2,r.envMap.value=i.texture,this._renderCube(e,0,n),r.envMap.value=e.texture,this._renderCube(i,0,n)}};function Uo(e,t,n){return new No(e,{minFilter:u,generateMipmaps:t,type:v,colorSpace:He,depthBuffer:n})}function Wo(e,t,n){return new ga({name:e,uniforms:t,vertexShader:W.cube_vert,fragmentShader:n,side:1,blending:0,depthTest:!1,depthWrite:!1})}function Go(){return Wo(`PMREMGGXConvolution`,{envMap:{value:null},roughness:{value:0},lodBias:{value:0}},`

		#define GGX_SAMPLES ${Lo}u

		varying vec3 vWorldDirection;

		uniform samplerCube envMap;
		uniform float roughness;
		uniform float lodBias;

		#include <common>

		// Van der Corput radical inverse
		float radicalInverse_VdC( uint bits ) {

			bits = ( bits << 16u ) | ( bits >> 16u );
			bits = ( ( bits & 0x55555555u ) << 1u ) | ( ( bits & 0xAAAAAAAAu ) >> 1u );
			bits = ( ( bits & 0x33333333u ) << 2u ) | ( ( bits & 0xCCCCCCCCu ) >> 2u );
			bits = ( ( bits & 0x0F0F0F0Fu ) << 4u ) | ( ( bits & 0xF0F0F0F0u ) >> 4u );
			bits = ( ( bits & 0x00FF00FFu ) << 8u ) | ( ( bits & 0xFF00FF00u ) >> 8u );
			return float( bits ) * 2.3283064365386963e-10; // / 0x100000000

		}

		// Hammersley sequence
		vec2 hammersley( uint i, uint N ) {

			return vec2( float( i ) / float( N ), radicalInverse_VdC( i ) );

		}

		void main() {

			vec3 N = normalize( vWorldDirection );

			// For very low roughness, just sample the environment directly
			if ( roughness < 0.001 ) {

				gl_FragColor = vec4( textureLod( envMap, N, 0.0 ).rgb, 1.0 );
				return;

			}

			float alpha = roughness * roughness;
			float alpha2 = alpha * alpha;

			// Tangent space basis for VNDF sampling
			vec3 up = abs( N.z ) < 0.999 ? vec3( 0.0, 0.0, 1.0 ) : vec3( 1.0, 0.0, 0.0 );
			vec3 tangent = normalize( cross( up, N ) );
			vec3 bitangent = cross( N, tangent );

			vec3 prefilteredColor = vec3( 0.0 );
			float totalWeight = 0.0;

			for ( uint i = 0u; i < GGX_SAMPLES; i ++ ) {

				vec2 Xi = hammersley( i, GGX_SAMPLES );

				// With V = N, sample the reflected direction directly.
				float invQ = 1.0 / ( 1.0 - Xi.x + alpha2 * Xi.x );
				float NdotL = ( 1.0 - Xi.x - alpha2 * Xi.x ) * invQ;

				if ( NdotL > 0.0 ) {

					float phi = 2.0 * PI * Xi.y;
					float sinTheta = 2.0 * alpha * sqrt( Xi.x * ( 1.0 - Xi.x ) ) * invQ;
					vec3 L = N * NdotL + ( tangent * cos( phi ) + bitangent * sin( phi ) ) * sinTheta;

					// Match the source mip to the sample's solid angle. The terms
					// independent of the sample are precomputed in lodBias.
					float d = alpha2 * invQ;
					float lod = max( log2( d ) + lodBias, 0.0 );

					// Weight by NdotL for the split-sum approximation
					prefilteredColor += textureLod( envMap, L, lod ).rgb * NdotL;
					totalWeight += NdotL;

				}

			}

			gl_FragColor = vec4( prefilteredColor / totalWeight, 1.0 );

		}
	`)}function Ko(){return Wo(`PMREMGGXIntegration`,{envMap:{value:null},roughness:{value:0},sourceLod:{value:0},sourceSize:{value:Ro}},`

		varying vec3 vWorldDirection;

		uniform samplerCube envMap;
		uniform float roughness;
		uniform float sourceLod;
		uniform int sourceSize;

		void main() {

			vec3 N = normalize( vWorldDirection );

			float alpha = roughness * roughness;
			float alpha2 = alpha * alpha;

			float texelSize = 2.0 / float( sourceSize );

			vec3 prefilteredColor = vec3( 0.0 );
			float totalWeight = 0.0;

			// Pair opposite texels: only the one in N's hemisphere contributes.
			for ( int face = 0; face < 3; face ++ ) {

				for ( int y = 0; y < sourceSize; y ++ ) {

					for ( int x = 0; x < sourceSize; x ++ ) {

						vec2 uv = ( vec2( x, y ) + 0.5 ) * texelSize - 1.0;
						vec3 texelDirection = face == 0 ? vec3( 1.0, uv ) : ( face == 1 ? vec3( uv.x, 1.0, uv.y ) : vec3( uv, 1.0 ) );

						float invDistance = inversesqrt( 1.0 + dot( uv, uv ) );
						float NdotL = dot( N, texelDirection );
						texelDirection *= NdotL < 0.0 ? - 1.0 : 1.0;
						NdotL = abs( NdotL ) * invDistance;

						// With V = N, NdotH squared is ( 1 + NdotL ) / 2. Common factors
						// in the GGX distribution and texel solid angle cancel when normalized.
						float d = 1.0 + alpha2 + ( alpha2 - 1.0 ) * NdotL;
						float weight = NdotL * invDistance * invDistance * invDistance / ( d * d );

						prefilteredColor += textureLod( envMap, texelDirection, sourceLod ).rgb * weight;
						totalWeight += weight;

					}

				}

			}

			gl_FragColor = vec4( prefilteredColor / totalWeight, 1.0 );

		}
	`)}function qo(){return Wo(`PMREMSphericalGaussianBlur`,{envMap:{value:null},sigma:{value:0}},`

		#define SAMPLES ${Io}
		#define GOLDEN_ANGLE 2.39996322973

		varying vec3 vWorldDirection;

		uniform samplerCube envMap;
		uniform float sigma;

		#include <common>

		void main() {

			vec3 outputDirection = normalize( vWorldDirection );

			vec3 up = abs( outputDirection.z ) < 0.999 ? vec3( 0.0, 0.0, 1.0 ) : vec3( 1.0, 0.0, 0.0 );
			vec3 tangent = normalize( cross( up, outputDirection ) );
			vec3 bitangent = cross( outputDirection, tangent );

			// Truncate the kernel at three standard deviations or at the antipode.
			float thetaMax = min( 3.0 * sigma, PI );
			float truncation = 1.0 - exp( - 0.5 * thetaMax * thetaMax / ( sigma * sigma ) );

			vec3 accumColor = vec3( 0.0 );
			float accumWeight = 0.0;

			for ( int i = 0; i < SAMPLES; i ++ ) {

				// Stratified inverse-CDF sampling of the Gaussian, placed on a golden-angle spiral.
				float stratum = ( float( i ) + 0.5 ) / float( SAMPLES );
				float theta = sigma * sqrt( - 2.0 * log( 1.0 - stratum * truncation ) );
				float phi = float( i ) * GOLDEN_ANGLE;

				vec3 offset = cos( phi ) * tangent + sin( phi ) * bitangent;
				vec3 sampleDirection = cos( theta ) * outputDirection + sin( theta ) * offset;

				// Correct the planar sample density to solid angle.
				float weight = sin( theta ) / theta;

				accumColor += weight * textureLod( envMap, sampleDirection, 0.0 ).rgb;
				accumWeight += weight;

			}

			gl_FragColor = vec4( accumColor / accumWeight, 1.0 );

		}
	`)}function Jo(){return Wo(`PMREMEquirectangularToCubemap`,{envMap:{value:null}},`

		varying vec3 vWorldDirection;

		uniform sampler2D envMap;

		#include <common>

		void main() {

			// Average four subpixel samples to preserve small, bright features.
			vec3 direction = normalize( vWorldDirection );
			vec3 dx = dFdx( direction ) * 0.25;
			vec3 dy = dFdy( direction ) * 0.25;

			vec3 color = textureLod( envMap, equirectUv( normalize( direction - dx - dy ) ), 0.0 ).rgb;
			color += textureLod( envMap, equirectUv( normalize( direction + dx - dy ) ), 0.0 ).rgb;
			color += textureLod( envMap, equirectUv( normalize( direction - dx + dy ) ), 0.0 ).rgb;
			color += textureLod( envMap, equirectUv( normalize( direction + dx + dy ) ), 0.0 ).rgb;
			gl_FragColor = vec4( color * 0.25, 1.0 );

		}
	`)}function Yo(){return Wo(`PMREMCubemapToCubemap`,{envMap:{value:null},flipEnvMap:{value:-1}},`

		varying vec3 vWorldDirection;

		uniform samplerCube envMap;
		uniform float flipEnvMap;

		void main() {

			gl_FragColor = vec4( textureCube( envMap, vec3( flipEnvMap * vWorldDirection.x, vWorldDirection.yz ) ).rgb, 1.0 );

		}
	`)}function Xo(e){let t=new WeakMap,n=new WeakMap,r=null;function i(e,t=!1){return e==null?null:t?o(e):a(e)}function a(n){if(n&&n.isTexture){let r=n.mapping;if(r===303||r===304){if(t.has(n))return s(t.get(n).texture,n.mapping);{let r=n.image;if(r&&r.height>0){let i=new No(r.height);return i.fromEquirectangularTexture(e,n),t.set(n,i),n.addEventListener(`dispose`,l),s(i.texture,n.mapping)}return null}}}return n}function o(t){if(t&&t.isTexture&&t.isPMREMTexture!==!0){let i=t.mapping,a=i===303||i===304,o=i===301||i===302;if(a||o){let i=n.get(t),s=i===void 0?0:i.texture.pmremVersion;if(t.isRenderTargetTexture&&t.pmremVersion!==s)return r===null&&(r=new Ho(e)),i=a?r.fromEquirectangular(t,i):r.fromCubemap(t,i),i.texture.pmremVersion=t.pmremVersion,n.set(t,i),i.texture;if(i!==void 0)return i.texture;{let s=t.image;return a&&s&&s.height>0||o&&s&&c(s)?(r===null&&(r=new Ho(e)),i=a?r.fromEquirectangular(t):r.fromCubemap(t),i.texture.pmremVersion=t.pmremVersion,n.set(t,i),t.addEventListener(`dispose`,u),i.texture):null}}}return t}function s(e,t){return t===303?e.mapping=301:t===304&&(e.mapping=302),e}function c(e){let t=0;for(let n=0;n<6;n++)e[n]!==void 0&&t++;return t===6}function l(e){let n=e.target;n.removeEventListener(`dispose`,l);let r=t.get(n);r!==void 0&&(t.delete(n),r.dispose())}function u(e){let t=e.target;t.removeEventListener(`dispose`,u);let r=n.get(t);r!==void 0&&(n.delete(t),r.dispose())}function d(){t=new WeakMap,n=new WeakMap,r!==null&&(r.dispose(),r=null)}return{get:i,dispose:d}}function Zo(e){let t={};function n(n){if(t[n]!==void 0)return t[n];let r=e.getExtension(n);return t[n]=r,r}return{has:function(e){return n(e)!==null},init:function(){n(`EXT_color_buffer_float`),n(`WEBGL_clip_cull_distance`),n(`OES_texture_float_linear`),n(`EXT_color_buffer_half_float`),n(`WEBGL_multisampled_render_to_texture`),n(`WEBGL_render_shared_exponent`)},get:function(e){let t=n(e);return t===null&&nt(`WebGLRenderer: `+e+` extension not supported.`),t}}}function Qo(e,t,n,r){let i={},a=new WeakMap,o=new FinalizationRegistry(e=>delete i[e]);function s(e){c(e.target)}function c(e){e.index!==null&&t.remove(e.index);for(let n in e.attributes)t.remove(e.attributes[n]);e.removeEventListener(`dispose`,s),delete i[e.id],o.unregister(e);let c=a.get(e);c&&(t.remove(c),a.delete(e)),r.releaseStatesOfGeometry(e),e.isInstancedBufferGeometry===!0&&delete e._maxInstanceCount,n.memory.geometries--}function l(e,t){return i[t.id]===void 0&&(t.addEventListener(`dispose`,s),i[t.id]=new WeakRef(t),o.register(t,t.id,t),n.memory.geometries++),t}function u(n){let r=n.attributes;for(let n in r)t.update(r[n],e.ARRAY_BUFFER)}function d(e){let n=e.index,r=e.attributes.position,i=0;if(r===void 0)return;let o=n===null?r.array.length/3-1:n.array.length,s=new(r.count>=65535?br:yr)(Math.ceil(o/3)*6,1),c=s.array;if(n!==null){let e=n.array;i=n.version;for(let t=0,n=0;t<o;t+=3){let r=e[t+0],i=e[t+1],a=e[t+2];c[n++]=r,c[n++]=i,c[n++]=i,c[n++]=a,c[n++]=a,c[n++]=r}}else{i=r.version;for(let e=0,t=0;e<o;e+=3){let n=e+0,r=e+1,i=e+2;c[t++]=n,c[t++]=r,c[t++]=r,c[t++]=i,c[t++]=i,c[t++]=n}}s.version=i;let l=a.get(e);l&&t.remove(l),a.set(e,s)}function f(e){let t=a.get(e);if(t){let n=e.index;n!==null&&t.version<n.version&&d(e)}else d(e);return a.get(e)}function p(){for(let e in i){let t=i[e].deref();t!==void 0&&c(t)}}return{get:l,update:u,getWireframeAttribute:f,dispose:p}}function $o(e,t,n){let r,i,a;this.setMode=function(e){r=e},this.setIndex=function(e){i=e.type,a=e.bytesPerElement},this.render=function(t,o){e.drawElements(r,o,i,t*a),n.update(o,r,1)},this.renderInstances=function(t,o,s){s!==0&&(e.drawElementsInstanced(r,o,i,t*a,s),n.update(o,r,s))},this.renderMultiDraw=function(e,a,o){if(o===0)return;t.get(`WEBGL_multi_draw`).multiDrawElementsWEBGL(r,a,0,i,e,0,o);let s=0;for(let e=0;e<o;e++)s+=a[e];n.update(s,r,1)}}function es(e){let t={geometries:0,textures:0},n={frame:0,calls:0,triangles:0,points:0,lines:0};function r(t,r,i){switch(n.calls++,r){case e.TRIANGLES:n.triangles+=t/3*i;break;case e.LINES:n.lines+=t/2*i;break;case e.LINE_STRIP:n.lines+=i*(t-1);break;case e.LINE_LOOP:n.lines+=i*t;break;case e.POINTS:n.points+=i*t;break;default:R(`WebGLInfo: Unknown draw mode:`,r)}}function i(){n.calls=0,n.triangles=0,n.points=0,n.lines=0}return{memory:t,render:n,programs:null,autoReset:!0,reset:i,update:r}}function ts(e,t,n){let r=new WeakMap,i=new Zt;function a(a,o,s){let c=a.morphTargetInfluences,l=o.morphAttributes.position||o.morphAttributes.normal||o.morphAttributes.color,u=l===void 0?0:l.length,d=r.get(o);if(d===void 0||d.count!==u){d!==void 0&&d.texture.dispose();let e=o.morphAttributes.position!==void 0,n=o.morphAttributes.normal!==void 0,a=o.morphAttributes.color!==void 0,s=o.morphAttributes.position||[],c=o.morphAttributes.normal||[],l=o.morphAttributes.color||[],f=0;e===!0&&(f=1),n===!0&&(f=2),a===!0&&(f=3);let p=o.attributes.position.count*f,m=1;p>t.maxTextureSize&&(m=Math.ceil(p/t.maxTextureSize),p=t.maxTextureSize);let h=new Float32Array(p*m*4*u),g=new en(h,p,m,u);g.type=_,g.needsUpdate=!0;let v=f*4;for(let t=0;t<u;t++){let r=s[t],o=c[t],u=l[t],d=p*m*4*t;for(let t=0;t<r.count;t++){let s=t*v;e===!0&&(i.fromBufferAttribute(r,t),h[d+s+0]=i.x,h[d+s+1]=i.y,h[d+s+2]=i.z,h[d+s+3]=0),n===!0&&(i.fromBufferAttribute(o,t),h[d+s+4]=i.x,h[d+s+5]=i.y,h[d+s+6]=i.z,h[d+s+7]=0),a===!0&&(i.fromBufferAttribute(u,t),h[d+s+8]=i.x,h[d+s+9]=i.y,h[d+s+10]=i.z,h[d+s+11]=u.itemSize===4?i.w:1)}}d={count:u,texture:g,size:new B(p,m)},r.set(o,d);function y(){g.dispose(),r.delete(o),o.removeEventListener(`dispose`,y)}o.addEventListener(`dispose`,y)}if(a.isInstancedMesh===!0&&a.morphTexture!==null)s.getUniforms().setValue(e,`morphTexture`,a.morphTexture,n);else{let t=0;for(let e=0;e<c.length;e++)t+=c[e];let n=o.morphTargetsRelative?1:1-t;s.getUniforms().setValue(e,`morphTargetBaseInfluence`,n),s.getUniforms().setValue(e,`morphTargetInfluences`,c)}s.getUniforms().setValue(e,`morphTargetsTexture`,d.texture,n),s.getUniforms().setValue(e,`morphTargetsTextureSize`,d.size)}return{update:a}}function ns(e,t,n,r,i){let a=new WeakMap;function o(r){let o=i.render.frame,s=r.geometry,l=t.get(r,s);if(a.get(l)!==o&&(t.update(l),a.set(l,o)),r.isInstancedMesh&&(r.hasEventListener(`dispose`,c)===!1&&r.addEventListener(`dispose`,c),a.get(r)!==o&&(n.update(r.instanceMatrix,e.ARRAY_BUFFER),r.instanceColor!==null&&n.update(r.instanceColor,e.ARRAY_BUFFER),a.set(r,o))),r.isSkinnedMesh){let e=r.skeleton;a.get(e)!==o&&(e.update(),a.set(e,o))}return l}function s(){a=new WeakMap}function c(e){let t=e.target;t.removeEventListener(`dispose`,c),r.releaseStatesOfObject(t),n.remove(t.instanceMatrix),t.instanceColor!==null&&n.remove(t.instanceColor)}return{update:o,dispose:s}}var rs={1:`LINEAR_TONE_MAPPING`,2:`REINHARD_TONE_MAPPING`,3:`CINEON_TONE_MAPPING`,4:`ACES_FILMIC_TONE_MAPPING`,6:`AGX_TONE_MAPPING`,7:`NEUTRAL_TONE_MAPPING`,5:`CUSTOM_TONE_MAPPING`};function is(e,t,n,r,i,a){let o=new $t(t,n,{type:e,depthBuffer:i,stencilBuffer:a,samples:r?4:0,storeMultisampledDepthBuffer:!1,storeMultisampledStencilBuffer:!1,resolveDepthBuffer:!1,resolveStencilBuffer:!1}),s=null,c=null,l=null,u=new Nr;u.setAttribute(`position`,new xr([-1,3,0,-1,-1,0,3,-1,0],3)),u.setAttribute(`uv`,new xr([0,2,0,0,2,0],2));let d=new _a({uniforms:{tDiffuse:{value:null}},vertexShader:`
			precision highp float;

			uniform mat4 modelViewMatrix;
			uniform mat4 projectionMatrix;

			attribute vec3 position;
			attribute vec2 uv;

			varying vec2 vUv;

			void main() {
				vUv = uv;
				gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
			}`,fragmentShader:`
			precision highp float;

			uniform sampler2D tDiffuse;

			varying vec2 vUv;

			#include <tonemapping_pars_fragment>
			#include <colorspace_pars_fragment>

			void main() {
				gl_FragColor = texture2D( tDiffuse, vUv );

				#ifdef LINEAR_TONE_MAPPING
					gl_FragColor.rgb = LinearToneMapping( gl_FragColor.rgb );
				#elif defined( REINHARD_TONE_MAPPING )
					gl_FragColor.rgb = ReinhardToneMapping( gl_FragColor.rgb );
				#elif defined( CINEON_TONE_MAPPING )
					gl_FragColor.rgb = CineonToneMapping( gl_FragColor.rgb );
				#elif defined( ACES_FILMIC_TONE_MAPPING )
					gl_FragColor.rgb = ACESFilmicToneMapping( gl_FragColor.rgb );
				#elif defined( AGX_TONE_MAPPING )
					gl_FragColor.rgb = AgXToneMapping( gl_FragColor.rgb );
				#elif defined( NEUTRAL_TONE_MAPPING )
					gl_FragColor.rgb = NeutralToneMapping( gl_FragColor.rgb );
				#elif defined( CUSTOM_TONE_MAPPING )
					gl_FragColor.rgb = CustomToneMapping( gl_FragColor.rgb );
				#endif

				#ifdef SRGB_TRANSFER
					gl_FragColor = sRGBTransferOETF( gl_FragColor );
				#endif
			}`,depthTest:!1,depthWrite:!1}),f=new Ci(u,d),p=new Ja(-1,1,1,-1,0,1),m=null,h=null,g=!1,_,y=null,b=[],S=!1;this.setSize=function(e,t){o.setSize(e,t),s!==null&&s.setSize(e,t),c!==null&&c.setSize(e,t);for(let n=0;n<b.length;n++){let r=b[n];r.setSize&&r.setSize(e,t)}},this.setEffects=function(e){b=e,S=b.length>0&&b[0].isRenderPass===!0;let t=o.width,n=o.height;b.length>0&&s===null&&(s=new $t(t,n,{type:v,depthBuffer:!1,stencilBuffer:!1}),c=new $t(t,n,{type:v,depthBuffer:!1,stencilBuffer:!1}));let r=i===!0&&b.some(e=>e.needsDepthTexture===!0);r!==(o.depthTexture!==null)&&(r===!0&&l===null&&(l=new ta(t,n),a===!0&&(l.format=O,l.type=x)),o.dispose(),o.depthTexture=r?l:null,o.resolveDepthBuffer=r,o.storeMultisampledDepthBuffer=r);for(let e=0;e<b.length;e++){let i=b[e];i.setSize&&i.setSize(t,n),r&&i.needsDepthTexture===!0&&i.setDepthTexture&&i.setDepthTexture(l)}},this.begin=function(e,t){if(g||e.toneMapping===0&&b.length===0)return!1;if(y=t,t!==null){let e=t.width,n=t.height;(o.width!==e||o.height!==n)&&this.setSize(e,n)}return S===!1&&e.setRenderTarget(o),_=e.toneMapping,e.toneMapping=0,!0},this.hasRenderPass=function(){return S},this.end=function(e,t){e.toneMapping=_,g=!0;let n=o,r=s;for(let i=0;i<b.length;i++){let a=b[i];a.enabled!==!1&&(a.render(e,r,n,t),a.needsSwap!==!1&&(n=r,r=r===s?c:s))}if(m!==e.outputColorSpace||h!==e.toneMapping){m=e.outputColorSpace,h=e.toneMapping,d.defines={},Bt.getTransfer(m)===`srgb`&&(d.defines.SRGB_TRANSFER=``);let t=rs[h];t&&(d.defines[t]=``),d.needsUpdate=!0}d.uniforms.tDiffuse.value=n.texture,e.setRenderTarget(y),e.render(f,p),y=null,g=!1},this.isCompositing=function(){return g},this.dispose=function(){o.dispose(),s!==null&&s.dispose(),c!==null&&c.dispose(),u.dispose(),d.dispose()}}var as=new Xt,os=new ta(1,1),ss=new na(1),cs=new en,ls=new tn,us=new $i,ds=[],fs=[],ps=new Float32Array(16),ms=new Float32Array(9),hs=new Float32Array(4);function gs(e,t,n){let r=e[0];if(r<=0||r>0)return e;let i=t*n,a=ds[i];if(a===void 0&&(a=new Float32Array(i),ds[i]=a),t!==0){r.toArray(a,0);for(let r=1,i=0;r!==t;++r)i+=n,e[r].toArray(a,i)}return a}function _s(e,t){if(e.length!==t.length)return!1;for(let n=0,r=e.length;n<r;n++)if(e[n]!==t[n])return!1;return!0}function vs(e,t){for(let n=0,r=t.length;n<r;n++)e[n]=t[n]}function ys(e,t){let n=fs[t];n===void 0&&(n=new Int32Array(t),fs[t]=n);for(let r=0;r!==t;++r)n[r]=e.allocateTextureUnit();return n}function bs(e,t){let n=this.cache;n[0]!==t&&(e.uniform1f(this.addr,t),n[0]=t)}function xs(e,t){let n=this.cache;if(t.x!==void 0)(n[0]!==t.x||n[1]!==t.y)&&(e.uniform2f(this.addr,t.x,t.y),n[0]=t.x,n[1]=t.y);else{if(_s(n,t))return;e.uniform2fv(this.addr,t),vs(n,t)}}function Ss(e,t){let n=this.cache;if(t.x!==void 0)(n[0]!==t.x||n[1]!==t.y||n[2]!==t.z)&&(e.uniform3f(this.addr,t.x,t.y,t.z),n[0]=t.x,n[1]=t.y,n[2]=t.z);else if(t.r!==void 0)(n[0]!==t.r||n[1]!==t.g||n[2]!==t.b)&&(e.uniform3f(this.addr,t.r,t.g,t.b),n[0]=t.r,n[1]=t.g,n[2]=t.b);else{if(_s(n,t))return;e.uniform3fv(this.addr,t),vs(n,t)}}function Cs(e,t){let n=this.cache;if(t.x!==void 0)(n[0]!==t.x||n[1]!==t.y||n[2]!==t.z||n[3]!==t.w)&&(e.uniform4f(this.addr,t.x,t.y,t.z,t.w),n[0]=t.x,n[1]=t.y,n[2]=t.z,n[3]=t.w);else{if(_s(n,t))return;e.uniform4fv(this.addr,t),vs(n,t)}}function ws(e,t){let n=this.cache,r=t.elements;if(r===void 0){if(_s(n,t))return;e.uniformMatrix2fv(this.addr,!1,t),vs(n,t)}else{if(_s(n,r))return;hs.set(r),e.uniformMatrix2fv(this.addr,!1,hs),vs(n,r)}}function Ts(e,t){let n=this.cache,r=t.elements;if(r===void 0){if(_s(n,t))return;e.uniformMatrix3fv(this.addr,!1,t),vs(n,t)}else{if(_s(n,r))return;ms.set(r),e.uniformMatrix3fv(this.addr,!1,ms),vs(n,r)}}function Es(e,t){let n=this.cache,r=t.elements;if(r===void 0){if(_s(n,t))return;e.uniformMatrix4fv(this.addr,!1,t),vs(n,t)}else{if(_s(n,r))return;ps.set(r),e.uniformMatrix4fv(this.addr,!1,ps),vs(n,r)}}function Ds(e,t){let n=this.cache;n[0]!==t&&(e.uniform1i(this.addr,t),n[0]=t)}function Os(e,t){let n=this.cache;if(t.x!==void 0)(n[0]!==t.x||n[1]!==t.y)&&(e.uniform2i(this.addr,t.x,t.y),n[0]=t.x,n[1]=t.y);else{if(_s(n,t))return;e.uniform2iv(this.addr,t),vs(n,t)}}function ks(e,t){let n=this.cache;if(t.x!==void 0)(n[0]!==t.x||n[1]!==t.y||n[2]!==t.z)&&(e.uniform3i(this.addr,t.x,t.y,t.z),n[0]=t.x,n[1]=t.y,n[2]=t.z);else{if(_s(n,t))return;e.uniform3iv(this.addr,t),vs(n,t)}}function As(e,t){let n=this.cache;if(t.x!==void 0)(n[0]!==t.x||n[1]!==t.y||n[2]!==t.z||n[3]!==t.w)&&(e.uniform4i(this.addr,t.x,t.y,t.z,t.w),n[0]=t.x,n[1]=t.y,n[2]=t.z,n[3]=t.w);else{if(_s(n,t))return;e.uniform4iv(this.addr,t),vs(n,t)}}function js(e,t){let n=this.cache;n[0]!==t&&(e.uniform1ui(this.addr,t),n[0]=t)}function Ms(e,t){let n=this.cache;if(t.x!==void 0)(n[0]!==t.x||n[1]!==t.y)&&(e.uniform2ui(this.addr,t.x,t.y),n[0]=t.x,n[1]=t.y);else{if(_s(n,t))return;e.uniform2uiv(this.addr,t),vs(n,t)}}function Ns(e,t){let n=this.cache;if(t.x!==void 0)(n[0]!==t.x||n[1]!==t.y||n[2]!==t.z)&&(e.uniform3ui(this.addr,t.x,t.y,t.z),n[0]=t.x,n[1]=t.y,n[2]=t.z);else{if(_s(n,t))return;e.uniform3uiv(this.addr,t),vs(n,t)}}function Ps(e,t){let n=this.cache;if(t.x!==void 0)(n[0]!==t.x||n[1]!==t.y||n[2]!==t.z||n[3]!==t.w)&&(e.uniform4ui(this.addr,t.x,t.y,t.z,t.w),n[0]=t.x,n[1]=t.y,n[2]=t.z,n[3]=t.w);else{if(_s(n,t))return;e.uniform4uiv(this.addr,t),vs(n,t)}}function Fs(e){return e.version===0&&(e.compareFunction=519,e.needsUpdate=!0),e}function Is(e,t,n){let r=this.cache,i=n.allocateTextureUnit();r[0]!==i&&(e.uniform1i(this.addr,i),r[0]=i);let a;a=this.type===e.SAMPLER_2D_SHADOW?Fs(os):as,n.setTexture2D(t||a,i)}function Ls(e,t,n){let r=this.cache,i=n.allocateTextureUnit();r[0]!==i&&(e.uniform1i(this.addr,i),r[0]=i),n.setTexture3D(t||ls,i)}function Rs(e,t,n){let r=this.cache,i=n.allocateTextureUnit();r[0]!==i&&(e.uniform1i(this.addr,i),r[0]=i);let a;a=this.type===e.SAMPLER_CUBE_SHADOW?Fs(ss):us,n.setTextureCube(t||a,i)}function zs(e,t,n){let r=this.cache,i=n.allocateTextureUnit();r[0]!==i&&(e.uniform1i(this.addr,i),r[0]=i),n.setTexture2DArray(t||cs,i)}function Bs(e){switch(e){case 5126:return bs;case 35664:return xs;case 35665:return Ss;case 35666:return Cs;case 35674:return ws;case 35675:return Ts;case 35676:return Es;case 5124:case 35670:return Ds;case 35667:case 35671:return Os;case 35668:case 35672:return ks;case 35669:case 35673:return As;case 5125:return js;case 36294:return Ms;case 36295:return Ns;case 36296:return Ps;case 35678:case 36198:case 36298:case 36306:case 35682:return Is;case 35679:case 36299:case 36307:return Ls;case 35680:case 36300:case 36308:case 36293:return Rs;case 36289:case 36303:case 36311:case 36292:return zs}}function Vs(e,t){e.uniform1fv(this.addr,t)}function Hs(e,t){let n=gs(t,this.size,2);e.uniform2fv(this.addr,n)}function Us(e,t){let n=gs(t,this.size,3);e.uniform3fv(this.addr,n)}function Ws(e,t){let n=gs(t,this.size,4);e.uniform4fv(this.addr,n)}function Gs(e,t){let n=gs(t,this.size,4);e.uniformMatrix2fv(this.addr,!1,n)}function Ks(e,t){let n=gs(t,this.size,9);e.uniformMatrix3fv(this.addr,!1,n)}function qs(e,t){let n=gs(t,this.size,16);e.uniformMatrix4fv(this.addr,!1,n)}function Js(e,t){e.uniform1iv(this.addr,t)}function Ys(e,t){e.uniform2iv(this.addr,t)}function Xs(e,t){e.uniform3iv(this.addr,t)}function Zs(e,t){e.uniform4iv(this.addr,t)}function Qs(e,t){e.uniform1uiv(this.addr,t)}function $s(e,t){e.uniform2uiv(this.addr,t)}function ec(e,t){e.uniform3uiv(this.addr,t)}function tc(e,t){e.uniform4uiv(this.addr,t)}function nc(e,t,n){let r=this.cache,i=t.length,a=ys(n,i);_s(r,a)||(e.uniform1iv(this.addr,a),vs(r,a));let o;o=this.type===e.SAMPLER_2D_SHADOW?Fs(os):as;for(let e=0;e!==i;++e)n.setTexture2D(t[e]||o,a[e])}function rc(e,t,n){let r=this.cache,i=t.length,a=ys(n,i);_s(r,a)||(e.uniform1iv(this.addr,a),vs(r,a));for(let e=0;e!==i;++e)n.setTexture3D(t[e]||ls,a[e])}function ic(e,t,n){let r=this.cache,i=t.length,a=ys(n,i);_s(r,a)||(e.uniform1iv(this.addr,a),vs(r,a));let o;o=this.type===e.SAMPLER_CUBE_SHADOW?Fs(ss):us;for(let e=0;e!==i;++e)n.setTextureCube(t[e]||o,a[e])}function ac(e,t,n){let r=this.cache,i=t.length,a=ys(n,i);_s(r,a)||(e.uniform1iv(this.addr,a),vs(r,a));for(let e=0;e!==i;++e)n.setTexture2DArray(t[e]||cs,a[e])}function oc(e){switch(e){case 5126:return Vs;case 35664:return Hs;case 35665:return Us;case 35666:return Ws;case 35674:return Gs;case 35675:return Ks;case 35676:return qs;case 5124:case 35670:return Js;case 35667:case 35671:return Ys;case 35668:case 35672:return Xs;case 35669:case 35673:return Zs;case 5125:return Qs;case 36294:return $s;case 36295:return ec;case 36296:return tc;case 35678:case 36198:case 36298:case 36306:case 35682:return nc;case 35679:case 36299:case 36307:return rc;case 35680:case 36300:case 36308:case 36293:return ic;case 36289:case 36303:case 36311:case 36292:return ac}}var sc=class{constructor(e,t,n){this.id=e,this.addr=n,this.cache=[],this.type=t.type,this.setValue=Bs(t.type)}},cc=class{constructor(e,t,n){this.id=e,this.addr=n,this.cache=[],this.type=t.type,this.size=t.size,this.setValue=oc(t.type)}},lc=class{constructor(e){this.id=e,this.seq=[],this.map={}}setValue(e,t,n){let r=this.seq;for(let i=0,a=r.length;i!==a;++i){let a=r[i];a.setValue(e,t[a.id],n)}}},uc=/(\w+)(\])?(\[|\.)?/g;function dc(e,t){e.seq.push(t),e.map[t.id]=t}function fc(e,t,n){let r=e.name,i=r.length;for(uc.lastIndex=0;;){let a=uc.exec(r),o=uc.lastIndex,s=a[1],c=a[2]===`]`,l=a[3];if(c&&(s|=0),l===void 0||l===`[`&&o+2===i){dc(n,l===void 0?new sc(s,e,t):new cc(s,e,t));break}{let e=n.map[s];e===void 0&&(e=new lc(s),dc(n,e)),n=e}}}var pc=class{constructor(e,t){this.seq=[],this.map={};let n=e.getProgramParameter(t,e.ACTIVE_UNIFORMS);for(let r=0;r<n;++r){let n=e.getActiveUniform(t,r);fc(n,e.getUniformLocation(t,n.name),this)}let r=[],i=[];for(let t of this.seq)t.type===e.SAMPLER_2D_SHADOW||t.type===e.SAMPLER_CUBE_SHADOW||t.type===e.SAMPLER_2D_ARRAY_SHADOW?r.push(t):i.push(t);r.length>0&&(this.seq=r.concat(i))}setValue(e,t,n,r){let i=this.map[t];i!==void 0&&i.setValue(e,n,r)}setOptional(e,t,n){let r=t[n];r!==void 0&&this.setValue(e,n,r)}static upload(e,t,n,r){for(let i=0,a=t.length;i!==a;++i){let a=t[i],o=n[a.id];o.needsUpdate!==!1&&a.setValue(e,o.value,r)}}static seqWithValue(e,t){let n=[];for(let r=0,i=e.length;r!==i;++r){let i=e[r];i.id in t&&n.push(i)}return n}};function mc(e,t,n){let r=e.createShader(t);return e.shaderSource(r,n),e.compileShader(r),r}var hc=37297,gc=0;function _c(e,t){let n=e.split(`
`),r=[],i=Math.max(t-6,0),a=Math.min(t+6,n.length);for(let e=i;e<a;e++){let i=e+1;r.push(`${i===t?`>`:` `} ${i}: ${n[e]}`)}return r.join(`
`)}var vc=new H;function yc(e){Bt._getMatrix(vc,Bt.workingColorSpace,e);let t=`mat3( ${vc.elements.map(e=>e.toFixed(4))} )`;switch(Bt.getTransfer(e)){case Ue:return[t,`LinearTransferOETF`];case We:return[t,`sRGBTransferOETF`];default:return L(`WebGLProgram: Unsupported color space: `,e),[t,`LinearTransferOETF`]}}function bc(e,t,n){let r=e.getShaderParameter(t,e.COMPILE_STATUS),i=(e.getShaderInfoLog(t)||``).trim();if(r&&i===``)return``;let a=/ERROR: 0:(\d+)/.exec(i);if(a){let r=parseInt(a[1]);return n.toUpperCase()+`

`+i+`

`+_c(e.getShaderSource(t),r)}return i}function xc(e,t){let n=yc(t);return[`vec4 ${e}( vec4 value ) {`,`	return ${n[1]}( vec4( ${n[0]} * value.rgb, value.a ) );`,`}`].join(`
`)}var Sc={1:`Linear`,2:`Reinhard`,3:`Cineon`,4:`ACESFilmic`,6:`AgX`,7:`Neutral`,5:`Custom`};function Cc(e,t){let n=Sc[t];return n===void 0?(L(`WebGLProgram: Unsupported toneMapping:`,t),`vec3 `+e+`( vec3 color ) { return LinearToneMapping( color ); }`):`vec3 `+e+`( vec3 color ) { return `+n+`ToneMapping( color ); }`}var wc=new V;function Tc(){return Bt.getLuminanceCoefficients(wc),[`float luminance( const in vec3 rgb ) {`,`	const vec3 weights = vec3( ${wc.x.toFixed(4)}, ${wc.y.toFixed(4)}, ${wc.z.toFixed(4)} );`,`	return dot( weights, rgb );`,`}`].join(`
`)}function Ec(e){return[e.extensionClipCullDistance?`#extension GL_ANGLE_clip_cull_distance : require`:``,e.extensionMultiDraw?`#extension GL_ANGLE_multi_draw : require`:``].filter(kc).join(`
`)}function Dc(e){let t=[];for(let n in e){let r=e[n];r!==!1&&t.push(`#define `+n+` `+r)}return t.join(`
`)}function Oc(e,t){let n={},r=e.getProgramParameter(t,e.ACTIVE_ATTRIBUTES);for(let i=0;i<r;i++){let r=e.getActiveAttrib(t,i),a=r.name,o=1;r.type===e.FLOAT_MAT2&&(o=2),r.type===e.FLOAT_MAT3&&(o=3),r.type===e.FLOAT_MAT4&&(o=4),n[a]={type:r.type,location:e.getAttribLocation(t,a),locationSize:o}}return n}function kc(e){return e!==``}function Ac(e,t){let n=t.numSpotLightShadows+t.numSpotLightMaps-t.numSpotLightShadowsWithMaps;return e.replace(/NUM_SUN_LIGHTS/g,t.numSunLights).replace(/NUM_DIR_LIGHTS/g,t.numDirLights).replace(/NUM_SPOT_LIGHTS/g,t.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,t.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,n).replace(/NUM_RECT_AREA_LIGHTS/g,t.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,t.numPointLights).replace(/NUM_HEMI_LIGHTS/g,t.numHemiLights).replace(/NUM_SUN_LIGHT_SHADOWS/g,t.numSunLightShadows).replace(/NUM_DIR_LIGHT_SHADOWS/g,t.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,t.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,t.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,t.numPointLightShadows).replace(/NUM_LIGHT_PROBE_GRIDS/g,t.numLightProbeGrids)}function jc(e,t){return e.replace(/NUM_CLIPPING_PLANES/g,t.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,t.numClippingPlanes-t.numClipIntersection)}var Mc=/^[ \t]*#include +<([\w\d./]+)>/gm;function Nc(e){return e.replace(Mc,Pc)}function Pc(e,t){let n=W[t];if(n===void 0)throw Error(`THREE.WebGLProgram: Can not resolve #include <`+t+`>`);return Nc(n)}var Fc=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function Ic(e){return e.replace(Fc,Lc)}function Lc(e,t,n,r){let i=``;for(let e=parseInt(t);e<parseInt(n);e++)i+=r.replace(/\[\s*i\s*\]/g,`[ `+e+` ]`).replace(/UNROLLED_LOOP_INDEX/g,e);return i}function Rc(e){let t=`precision ${e.precision} float;
	precision ${e.precision} int;
	precision ${e.precision} sampler2D;
	precision ${e.precision} samplerCube;
	precision ${e.precision} sampler3D;
	precision ${e.precision} sampler2DArray;
	precision ${e.precision} sampler2DShadow;
	precision ${e.precision} samplerCubeShadow;
	precision ${e.precision} sampler2DArrayShadow;
	precision ${e.precision} isampler2D;
	precision ${e.precision} isampler3D;
	precision ${e.precision} isamplerCube;
	precision ${e.precision} isampler2DArray;
	precision ${e.precision} usampler2D;
	precision ${e.precision} usampler3D;
	precision ${e.precision} usamplerCube;
	precision ${e.precision} usampler2DArray;
	`;return e.precision===`highp`?t+=`
#define HIGH_PRECISION`:e.precision===`mediump`?t+=`
#define MEDIUM_PRECISION`:e.precision===`lowp`&&(t+=`
#define LOW_PRECISION`),t}var zc={1:`SHADOWMAP_TYPE_PCF`,3:`SHADOWMAP_TYPE_VSM`};function Bc(e){return zc[e.shadowMapType]||`SHADOWMAP_TYPE_BASIC`}var Vc={302:`ENVMAP_MODE_REFRACTION`};function Hc(e){return e.envMap===!1?`ENVMAP_MODE_REFLECTION`:Vc[e.envMapMode]||`ENVMAP_MODE_REFLECTION`}var Uc={0:`ENVMAP_BLENDING_MULTIPLY`,1:`ENVMAP_BLENDING_MIX`,2:`ENVMAP_BLENDING_ADD`};function Wc(e){return e.envMap===!1?`ENVMAP_BLENDING_NONE`:Uc[e.combine]||`ENVMAP_BLENDING_NONE`}function Gc(e,t,n,r){let i=e.getContext(),a=n.defines,o=n.vertexShader,s=n.fragmentShader,c=Bc(n),l=n.envMapPMREM===!0?`ENVMAP_TYPE_PMREM`:`ENVMAP_TYPE_CUBE`,u=Hc(n),d=Wc(n),f=Ec(n),p=Dc(a),m=i.createProgram(),h,g,_=n.glslVersion?`#version `+n.glslVersion+`
`:``;n.isRawShaderMaterial?(h=[`#define SHADER_TYPE `+n.shaderType,`#define SHADER_NAME `+n.shaderName,p].filter(kc).join(`
`),h.length>0&&(h+=`
`),g=[`#define SHADER_TYPE `+n.shaderType,`#define SHADER_NAME `+n.shaderName,p].filter(kc).join(`
`),g.length>0&&(g+=`
`)):(h=[Rc(n),`#define SHADER_TYPE `+n.shaderType,`#define SHADER_NAME `+n.shaderName,p,n.extensionClipCullDistance?`#define USE_CLIP_DISTANCE`:``,n.batching?`#define USE_BATCHING`:``,n.batchingColor?`#define USE_BATCHING_COLOR`:``,n.instancing?`#define USE_INSTANCING`:``,n.instancingColor?`#define USE_INSTANCING_COLOR`:``,n.instancingMorph?`#define USE_INSTANCING_MORPH`:``,n.useFog&&n.fog?`#define USE_FOG`:``,n.useFog&&n.fogExp2?`#define FOG_EXP2`:``,n.map?`#define USE_MAP`:``,n.envMap?`#define USE_ENVMAP`:``,n.envMap?`#define `+u:``,n.lightMap?`#define USE_LIGHTMAP`:``,n.aoMap?`#define USE_AOMAP`:``,n.bumpMap?`#define USE_BUMPMAP`:``,n.normalMap?`#define USE_NORMALMAP`:``,n.normalMapObjectSpace?`#define USE_NORMALMAP_OBJECTSPACE`:``,n.normalMapTangentSpace?`#define USE_NORMALMAP_TANGENTSPACE`:``,n.displacementMap?`#define USE_DISPLACEMENTMAP`:``,n.emissiveMap?`#define USE_EMISSIVEMAP`:``,n.anisotropy?`#define USE_ANISOTROPY`:``,n.anisotropyMap?`#define USE_ANISOTROPYMAP`:``,n.clearcoatMap?`#define USE_CLEARCOATMAP`:``,n.clearcoatRoughnessMap?`#define USE_CLEARCOAT_ROUGHNESSMAP`:``,n.clearcoatNormalMap?`#define USE_CLEARCOAT_NORMALMAP`:``,n.diffuseRoughnessMap?`#define USE_DIFFUSE_ROUGHNESSMAP`:``,n.iridescenceMap?`#define USE_IRIDESCENCEMAP`:``,n.iridescenceThicknessMap?`#define USE_IRIDESCENCE_THICKNESSMAP`:``,n.specularMap?`#define USE_SPECULARMAP`:``,n.specularColorMap?`#define USE_SPECULAR_COLORMAP`:``,n.specularIntensityMap?`#define USE_SPECULAR_INTENSITYMAP`:``,n.roughnessMap?`#define USE_ROUGHNESSMAP`:``,n.metalnessMap?`#define USE_METALNESSMAP`:``,n.alphaMap?`#define USE_ALPHAMAP`:``,n.alphaHash?`#define USE_ALPHAHASH`:``,n.transmission?`#define USE_TRANSMISSION`:``,n.transmissionMap?`#define USE_TRANSMISSIONMAP`:``,n.thicknessMap?`#define USE_THICKNESSMAP`:``,n.sheenColorMap?`#define USE_SHEEN_COLORMAP`:``,n.sheenRoughnessMap?`#define USE_SHEEN_ROUGHNESSMAP`:``,n.mapUv?`#define MAP_UV `+n.mapUv:``,n.alphaMapUv?`#define ALPHAMAP_UV `+n.alphaMapUv:``,n.lightMapUv?`#define LIGHTMAP_UV `+n.lightMapUv:``,n.aoMapUv?`#define AOMAP_UV `+n.aoMapUv:``,n.emissiveMapUv?`#define EMISSIVEMAP_UV `+n.emissiveMapUv:``,n.bumpMapUv?`#define BUMPMAP_UV `+n.bumpMapUv:``,n.normalMapUv?`#define NORMALMAP_UV `+n.normalMapUv:``,n.displacementMapUv?`#define DISPLACEMENTMAP_UV `+n.displacementMapUv:``,n.metalnessMapUv?`#define METALNESSMAP_UV `+n.metalnessMapUv:``,n.roughnessMapUv?`#define ROUGHNESSMAP_UV `+n.roughnessMapUv:``,n.anisotropyMapUv?`#define ANISOTROPYMAP_UV `+n.anisotropyMapUv:``,n.clearcoatMapUv?`#define CLEARCOATMAP_UV `+n.clearcoatMapUv:``,n.clearcoatNormalMapUv?`#define CLEARCOAT_NORMALMAP_UV `+n.clearcoatNormalMapUv:``,n.clearcoatRoughnessMapUv?`#define CLEARCOAT_ROUGHNESSMAP_UV `+n.clearcoatRoughnessMapUv:``,n.diffuseRoughnessMapUv?`#define DIFFUSE_ROUGHNESSMAP_UV `+n.diffuseRoughnessMapUv:``,n.iridescenceMapUv?`#define IRIDESCENCEMAP_UV `+n.iridescenceMapUv:``,n.iridescenceThicknessMapUv?`#define IRIDESCENCE_THICKNESSMAP_UV `+n.iridescenceThicknessMapUv:``,n.sheenColorMapUv?`#define SHEEN_COLORMAP_UV `+n.sheenColorMapUv:``,n.sheenRoughnessMapUv?`#define SHEEN_ROUGHNESSMAP_UV `+n.sheenRoughnessMapUv:``,n.specularMapUv?`#define SPECULARMAP_UV `+n.specularMapUv:``,n.specularColorMapUv?`#define SPECULAR_COLORMAP_UV `+n.specularColorMapUv:``,n.specularIntensityMapUv?`#define SPECULAR_INTENSITYMAP_UV `+n.specularIntensityMapUv:``,n.transmissionMapUv?`#define TRANSMISSIONMAP_UV `+n.transmissionMapUv:``,n.thicknessMapUv?`#define THICKNESSMAP_UV `+n.thicknessMapUv:``,n.vertexTangents&&n.flatShading===!1?`#define USE_TANGENT`:``,n.vertexNormals?`#define HAS_NORMAL`:``,n.vertexColors?`#define USE_COLOR`:``,n.vertexAlphas?`#define USE_COLOR_ALPHA`:``,n.vertexUv1s?`#define USE_UV1`:``,n.vertexUv2s?`#define USE_UV2`:``,n.vertexUv3s?`#define USE_UV3`:``,n.pointsUvs?`#define USE_POINTS_UV`:``,n.flatShading?`#define FLAT_SHADED`:``,n.skinning?`#define USE_SKINNING`:``,n.morphTargets?`#define USE_MORPHTARGETS`:``,n.morphNormals&&n.flatShading===!1?`#define USE_MORPHNORMALS`:``,n.morphColors?`#define USE_MORPHCOLORS`:``,n.morphTargetsCount>0?`#define MORPHTARGETS_TEXTURE_STRIDE `+n.morphTextureStride:``,n.morphTargetsCount>0?`#define MORPHTARGETS_COUNT `+n.morphTargetsCount:``,n.doubleSided?`#define DOUBLE_SIDED`:``,n.flipSided?`#define FLIP_SIDED`:``,n.shadowMapEnabled?`#define USE_SHADOWMAP`:``,n.shadowMapEnabled?`#define `+c:``,n.sizeAttenuation?`#define USE_SIZEATTENUATION`:``,n.numLightProbes>0?`#define USE_LIGHT_PROBES`:``,n.logarithmicDepthBuffer?`#define USE_LOGARITHMIC_DEPTH_BUFFER`:``,n.reversedDepthBuffer?`#define USE_REVERSED_DEPTH_BUFFER`:``,`uniform mat4 modelMatrix;`,`uniform mat4 modelViewMatrix;`,`uniform mat4 projectionMatrix;`,`uniform mat4 viewMatrix;`,`uniform mat3 normalMatrix;`,`uniform vec3 cameraPosition;`,`uniform bool isOrthographic;`,`#ifdef USE_INSTANCING`,`	attribute mat4 instanceMatrix;`,`#endif`,`#ifdef USE_INSTANCING_COLOR`,`	attribute vec3 instanceColor;`,`#endif`,`#ifdef USE_INSTANCING_MORPH`,`	uniform sampler2D morphTexture;`,`#endif`,`attribute vec3 position;`,`attribute vec3 normal;`,`attribute vec2 uv;`,`#ifdef USE_UV1`,`	attribute vec2 uv1;`,`#endif`,`#ifdef USE_UV2`,`	attribute vec2 uv2;`,`#endif`,`#ifdef USE_UV3`,`	attribute vec2 uv3;`,`#endif`,`#ifdef USE_TANGENT`,`	attribute vec4 tangent;`,`#endif`,`#if defined( USE_COLOR_ALPHA )`,`	attribute vec4 color;`,`#elif defined( USE_COLOR )`,`	attribute vec3 color;`,`#endif`,`#ifdef USE_SKINNING`,`	attribute vec4 skinIndex;`,`	attribute vec4 skinWeight;`,`#endif`,`
`].filter(kc).join(`
`),g=[Rc(n),`#define SHADER_TYPE `+n.shaderType,`#define SHADER_NAME `+n.shaderName,p,n.useFog&&n.fog?`#define USE_FOG`:``,n.useFog&&n.fogExp2?`#define FOG_EXP2`:``,n.alphaToCoverage?`#define ALPHA_TO_COVERAGE`:``,n.map?`#define USE_MAP`:``,n.matcap?`#define USE_MATCAP`:``,n.envMap?`#define USE_ENVMAP`:``,n.envMap?`#define `+l:``,n.envMap?`#define `+u:``,n.envMap?`#define `+d:``,n.envMapPMREM?`#define ENVMAP_MAX_LOD `+n.envMapMaxLod+`.0`:``,n.envMapPMREM?`#define ENVMAP_SIZE `+n.envMapSize+`.0`:``,n.lightMap?`#define USE_LIGHTMAP`:``,n.aoMap?`#define USE_AOMAP`:``,n.bumpMap?`#define USE_BUMPMAP`:``,n.normalMap?`#define USE_NORMALMAP`:``,n.normalMapObjectSpace?`#define USE_NORMALMAP_OBJECTSPACE`:``,n.normalMapTangentSpace?`#define USE_NORMALMAP_TANGENTSPACE`:``,n.packedNormalMap?`#define USE_PACKED_NORMALMAP`:``,n.emissiveMap?`#define USE_EMISSIVEMAP`:``,n.anisotropy?`#define USE_ANISOTROPY`:``,n.anisotropyMap?`#define USE_ANISOTROPYMAP`:``,n.clearcoat?`#define USE_CLEARCOAT`:``,n.clearcoatMap?`#define USE_CLEARCOATMAP`:``,n.clearcoatRoughnessMap?`#define USE_CLEARCOAT_ROUGHNESSMAP`:``,n.clearcoatNormalMap?`#define USE_CLEARCOAT_NORMALMAP`:``,n.diffuseRoughness?`#define USE_DIFFUSE_ROUGHNESS`:``,n.diffuseRoughnessMap?`#define USE_DIFFUSE_ROUGHNESSMAP`:``,n.dispersion?`#define USE_DISPERSION`:``,n.retroreflection?`#define USE_RETROREFLECTION`:``,n.iridescence?`#define USE_IRIDESCENCE`:``,n.iridescenceMap?`#define USE_IRIDESCENCEMAP`:``,n.iridescenceThicknessMap?`#define USE_IRIDESCENCE_THICKNESSMAP`:``,n.specularMap?`#define USE_SPECULARMAP`:``,n.specularColorMap?`#define USE_SPECULAR_COLORMAP`:``,n.specularIntensityMap?`#define USE_SPECULAR_INTENSITYMAP`:``,n.roughnessMap?`#define USE_ROUGHNESSMAP`:``,n.metalnessMap?`#define USE_METALNESSMAP`:``,n.alphaMap?`#define USE_ALPHAMAP`:``,n.alphaTest?`#define USE_ALPHATEST`:``,n.alphaHash?`#define USE_ALPHAHASH`:``,n.sheen?`#define USE_SHEEN`:``,n.sheenColorMap?`#define USE_SHEEN_COLORMAP`:``,n.sheenRoughnessMap?`#define USE_SHEEN_ROUGHNESSMAP`:``,n.transmission?`#define USE_TRANSMISSION`:``,n.transmissionMap?`#define USE_TRANSMISSIONMAP`:``,n.thicknessMap?`#define USE_THICKNESSMAP`:``,n.vertexTangents&&n.flatShading===!1?`#define USE_TANGENT`:``,n.vertexColors||n.instancingColor?`#define USE_COLOR`:``,n.vertexAlphas||n.batchingColor?`#define USE_COLOR_ALPHA`:``,n.vertexUv1s?`#define USE_UV1`:``,n.vertexUv2s?`#define USE_UV2`:``,n.vertexUv3s?`#define USE_UV3`:``,n.pointsUvs?`#define USE_POINTS_UV`:``,n.gradientMap?`#define USE_GRADIENTMAP`:``,n.flatShading?`#define FLAT_SHADED`:``,n.doubleSided?`#define DOUBLE_SIDED`:``,n.flipSided?`#define FLIP_SIDED`:``,n.shadowMapEnabled?`#define USE_SHADOWMAP`:``,n.shadowMapEnabled?`#define `+c:``,n.premultipliedAlpha?`#define PREMULTIPLIED_ALPHA`:``,n.numLightProbes>0?`#define USE_LIGHT_PROBES`:``,n.decodeVideoTexture?`#define DECODE_VIDEO_TEXTURE`:``,n.decodeVideoTextureEmissive?`#define DECODE_VIDEO_TEXTURE_EMISSIVE`:``,n.logarithmicDepthBuffer?`#define USE_LOGARITHMIC_DEPTH_BUFFER`:``,n.reversedDepthBuffer?`#define USE_REVERSED_DEPTH_BUFFER`:``,`uniform mat4 viewMatrix;`,`uniform vec3 cameraPosition;`,`uniform bool isOrthographic;`,n.toneMapping===0?``:`#define TONE_MAPPING`,n.toneMapping===0?``:W.tonemapping_pars_fragment,n.toneMapping===0?``:Cc(`toneMapping`,n.toneMapping),n.dithering?`#define DITHERING`:``,n.opaque?`#define OPAQUE`:``,W.colorspace_pars_fragment,xc(`linearToOutputTexel`,n.outputColorSpace),Tc(),n.useDepthPacking?`#define DEPTH_PACKING `+n.depthPacking:``,`
`].filter(kc).join(`
`)),o=Nc(o),o=Ac(o,n),o=jc(o,n),s=Nc(s),s=Ac(s,n),s=jc(s,n),o=Ic(o),s=Ic(s),n.isRawShaderMaterial!==!0&&(_=`#version 300 es
`,h=[f,`#define attribute in`,`#define varying out`,`#define texture2D texture`].join(`
`)+`
`+h,g=[`#define varying in`,n.glslVersion===`300 es`?``:`layout(location = 0) out highp vec4 pc_fragColor;`,n.glslVersion===`300 es`?``:`#define gl_FragColor pc_fragColor`,`#define gl_FragDepthEXT gl_FragDepth`,`#define texture2D texture`,`#define textureCube texture`,`#define texture2DProj textureProj`,`#define texture2DLodEXT textureLod`,`#define texture2DProjLodEXT textureProjLod`,`#define textureCubeLodEXT textureLod`,`#define texture2DGradEXT textureGrad`,`#define texture2DProjGradEXT textureProjGrad`,`#define textureCubeGradEXT textureGrad`].join(`
`)+`
`+g);let v=_+h+o,y=_+g+s,b=mc(i,i.VERTEX_SHADER,v),x=mc(i,i.FRAGMENT_SHADER,y);i.attachShader(m,b),i.attachShader(m,x),n.index0AttributeName===void 0?n.hasPositionAttribute===!0&&i.bindAttribLocation(m,0,`position`):i.bindAttribLocation(m,0,n.index0AttributeName),i.linkProgram(m);function S(t){if(e.debug.checkShaderErrors){let n=i.getProgramInfoLog(m)||``,r=i.getShaderInfoLog(b)||``,a=i.getShaderInfoLog(x)||``,o=n.trim(),s=r.trim(),c=a.trim(),l=!0,u=!0;if(i.getProgramParameter(m,i.LINK_STATUS)===!1){if(l=!1,typeof e.debug.onShaderError==`function`)e.debug.onShaderError(i,m,b,x);else{let e=bc(i,b,`vertex`),n=bc(i,x,`fragment`);R(`WebGLProgram: Shader Error `+i.getError()+` - VALIDATE_STATUS `+i.getProgramParameter(m,i.VALIDATE_STATUS)+`

Material Name: `+t.name+`
Material Type: `+t.type+`

Program Info Log: `+o+`
`+e+`
`+n)}}else o===``?(s===``||c===``)&&(u=!1):L(`WebGLProgram: Program Info Log:`,o);u&&(t.diagnostics={runnable:l,programLog:o,vertexShader:{log:s,prefix:h},fragmentShader:{log:c,prefix:g}})}i.deleteShader(b),i.deleteShader(x),C=new pc(i,m),w=Oc(i,m)}let C;this.getUniforms=function(){return C===void 0&&S(this),C};let w;this.getAttributes=function(){return w===void 0&&S(this),w};let T=n.rendererExtensionParallelShaderCompile===!1;return this.isReady=function(){return T===!1&&(T=i.getProgramParameter(m,hc)),T},this.destroy=function(){r.releaseStatesOfProgram(this),i.deleteProgram(m),this.program=void 0},this.type=n.shaderType,this.name=n.shaderName,this.id=gc++,this.cacheKey=t,this.usedTimes=1,this.program=m,this.vertexShader=b,this.fragmentShader=x,this}var Kc=0,qc=class{constructor(){this.shaderCache=new Map,this.materialCache=new Map}update(e,t,n){let r=this._getShaderCacheForMaterial(e);return r.has(t)===!1&&(r.add(t),t.usedTimes++),r.has(n)===!1&&(r.add(n),n.usedTimes++),this}remove(e){let t=this.materialCache.get(e);for(let e of t)e.usedTimes--,e.usedTimes===0&&this.shaderCache.delete(e.code);return this.materialCache.delete(e),this}getVertexShaderStage(e){return this._getShaderStage(e.vertexShader)}getFragmentShaderStage(e){return this._getShaderStage(e.fragmentShader)}dispose(){this.shaderCache.clear(),this.materialCache.clear()}_getShaderCacheForMaterial(e){let t=this.materialCache,n=t.get(e);return n===void 0&&(n=new Set,t.set(e,n)),n}_getShaderStage(e){let t=this.shaderCache,n=t.get(e);return n===void 0&&(n=new Jc(e),t.set(e,n)),n}},Jc=class{constructor(e){this.id=Kc++,this.code=e,this.usedTimes=0}};function Yc(e){return e===1030||e===37490||e===36285}function Xc(e,t,n,r,i,a){let o=new mn,s=new qc,c=new Set,l=[],u=new Map,d=r.logarithmicDepthBuffer,f={MeshDepthMaterial:`depth`,MeshDistanceMaterial:`distance`,MeshNormalMaterial:`normal`,MeshBasicMaterial:`basic`,MeshLambertMaterial:`lambert`,MeshPhongMaterial:`phong`,MeshToonMaterial:`toon`,MeshStandardMaterial:`physical`,MeshPhysicalMaterial:`physical`,MeshMatcapMaterial:`matcap`,LineBasicMaterial:`basic`,LineDashedMaterial:`dashed`,PointsMaterial:`points`,ShadowMaterial:`shadow`,SpriteMaterial:`sprite`};function p(e){return c.add(e),e===0?`uv`:`uv${e}`}function m(i,o,l,u,m,h){let g=u.fog,_=m.geometry,v=i.isMeshStandardMaterial||i.isMeshLambertMaterial||i.isMeshPhongMaterial?u.environment:null,y=i.isMeshStandardMaterial||i.isMeshLambertMaterial&&!i.envMap||i.isMeshPhongMaterial&&!i.envMap,b=t.get(i.envMap||v,y),x=f[i.type],S=r.precision;i.precision!==null&&(S=r.getMaxPrecision(i.precision),S!==i.precision&&L(`WebGLProgram.getParameters:`,i.precision,`not supported, using`,S,`instead.`));let C=_.morphAttributes.position||_.morphAttributes.normal||_.morphAttributes.color,w=C===void 0?0:C.length,T=0;_.morphAttributes.position!==void 0&&(T=1),_.morphAttributes.normal!==void 0&&(T=2),_.morphAttributes.color!==void 0&&(T=3);let E,D,O,k;if(x){let e=wo[x];E=e.vertexShader,D=e.fragmentShader}else{E=i.vertexShader,D=i.fragmentShader;let e=s.getVertexShaderStage(i),t=s.getFragmentShaderStage(i);s.update(i,e,t),O=e.id,k=t.id}let A=e.getRenderTarget(),ee=e.state.buffers.depth.getReversed(),te=m.isInstancedMesh===!0,ne=m.isBatchedMesh===!0,j=!!i.map,re=!!i.matcap,M=!!b,ie=M&&b.isPMREMTexture===!0,ae=!!i.aoMap,oe=!!i.lightMap,se=!!i.bumpMap&&i.wireframe===!1,ce=!!i.normalMap,le=!!i.displacementMap,ue=!!i.emissiveMap,N=!!i.metalnessMap,de=!!i.roughnessMap,fe=i.anisotropy>0,pe=i.clearcoat>0,me=i.diffuseRoughness>0,he=i.dispersion>0,ge=i.retroreflectivity>0,_e=i.iridescence>0,ve=i.sheen>0,ye=i.transmission>0,be=fe&&!!i.anisotropyMap,xe=pe&&!!i.clearcoatMap,Se=pe&&!!i.clearcoatNormalMap,Ce=pe&&!!i.clearcoatRoughnessMap,we=me&&!!i.diffuseRoughnessMap,Te=_e&&!!i.iridescenceMap,Ee=_e&&!!i.iridescenceThicknessMap,De=ve&&!!i.sheenColorMap,Oe=ve&&!!i.sheenRoughnessMap,ke=!!i.specularMap,Ae=!!i.specularColorMap,je=!!i.specularIntensityMap,Me=ye&&!!i.transmissionMap,Ne=ye&&!!i.thicknessMap,Pe=!!i.gradientMap,Fe=!!i.alphaMap,P=i.alphaTest>0,Ie=!!i.alphaHash,Le=!!i.extensions,Re=0;i.toneMapped&&(A===null||A.isXRRenderTarget===!0)&&(Re=e.toneMapping);let F=ie?b.isCompressedCubeTexture?b.image[0].mipmaps:b.mipmaps:null,ze={shaderID:x,shaderType:i.type,shaderName:i.name,vertexShader:E,fragmentShader:D,defines:i.defines,customVertexShaderID:O,customFragmentShaderID:k,isRawShaderMaterial:i.isRawShaderMaterial===!0,glslVersion:i.glslVersion,precision:S,batching:ne,batchingColor:ne&&m._colorsTexture!==null,instancing:te,instancingColor:te&&m.instanceColor!==null,instancingMorph:te&&m.morphTexture!==null,outputColorSpace:A===null?e.outputColorSpace:A.isXRRenderTarget===!0?A.texture.colorSpace:Bt.workingColorSpace,alphaToCoverage:!!i.alphaToCoverage,map:j,matcap:re,envMap:M,envMapMode:M&&b.mapping,envMapPMREM:ie,envMapMaxLod:ie?F.length-1:null,envMapSize:ie?F[0].width:null,aoMap:ae,lightMap:oe,bumpMap:se,normalMap:ce,displacementMap:le,emissiveMap:ue,normalMapObjectSpace:ce&&i.normalMapType===1,normalMapTangentSpace:ce&&i.normalMapType===0,packedNormalMap:ce&&i.normalMapType===0&&Yc(i.normalMap.format),metalnessMap:N,roughnessMap:de,anisotropy:fe,anisotropyMap:be,clearcoat:pe,clearcoatMap:xe,clearcoatNormalMap:Se,clearcoatRoughnessMap:Ce,diffuseRoughness:me,diffuseRoughnessMap:we,dispersion:he,retroreflection:ge,iridescence:_e,iridescenceMap:Te,iridescenceThicknessMap:Ee,sheen:ve,sheenColorMap:De,sheenRoughnessMap:Oe,specularMap:ke,specularColorMap:Ae,specularIntensityMap:je,transmission:ye,transmissionMap:Me,thicknessMap:Ne,gradientMap:Pe,opaque:i.transparent===!1&&i.blending===1&&i.alphaToCoverage===!1,alphaMap:Fe,alphaTest:P,alphaHash:Ie,combine:i.combine,mapUv:j&&p(i.map.channel),aoMapUv:ae&&p(i.aoMap.channel),lightMapUv:oe&&p(i.lightMap.channel),bumpMapUv:se&&p(i.bumpMap.channel),normalMapUv:ce&&p(i.normalMap.channel),displacementMapUv:le&&p(i.displacementMap.channel),emissiveMapUv:ue&&p(i.emissiveMap.channel),metalnessMapUv:N&&p(i.metalnessMap.channel),roughnessMapUv:de&&p(i.roughnessMap.channel),anisotropyMapUv:be&&p(i.anisotropyMap.channel),clearcoatMapUv:xe&&p(i.clearcoatMap.channel),clearcoatNormalMapUv:Se&&p(i.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:Ce&&p(i.clearcoatRoughnessMap.channel),diffuseRoughnessMapUv:we&&p(i.diffuseRoughnessMap.channel),iridescenceMapUv:Te&&p(i.iridescenceMap.channel),iridescenceThicknessMapUv:Ee&&p(i.iridescenceThicknessMap.channel),sheenColorMapUv:De&&p(i.sheenColorMap.channel),sheenRoughnessMapUv:Oe&&p(i.sheenRoughnessMap.channel),specularMapUv:ke&&p(i.specularMap.channel),specularColorMapUv:Ae&&p(i.specularColorMap.channel),specularIntensityMapUv:je&&p(i.specularIntensityMap.channel),transmissionMapUv:Me&&p(i.transmissionMap.channel),thicknessMapUv:Ne&&p(i.thicknessMap.channel),alphaMapUv:Fe&&p(i.alphaMap.channel),vertexTangents:!!_.attributes.tangent&&(ce||fe),vertexNormals:!!_.attributes.normal,vertexColors:i.vertexColors,vertexAlphas:i.vertexColors===!0&&!!_.attributes.color&&_.attributes.color.itemSize===4,pointsUvs:m.isPoints===!0&&!!_.attributes.uv&&(j||Fe),fog:!!g,useFog:i.fog===!0,fogExp2:!!g&&g.isFogExp2,flatShading:i.wireframe===!1&&(i.flatShading===!0||_.attributes.normal===void 0&&ce===!1&&(i.isMeshLambertMaterial||i.isMeshPhongMaterial||i.isMeshStandardMaterial||i.isMeshPhysicalMaterial)),sizeAttenuation:i.sizeAttenuation===!0,logarithmicDepthBuffer:d,reversedDepthBuffer:ee,skinning:m.isSkinnedMesh===!0,hasPositionAttribute:_.attributes.position!==void 0,morphTargets:_.morphAttributes.position!==void 0,morphNormals:_.morphAttributes.normal!==void 0,morphColors:_.morphAttributes.color!==void 0,morphTargetsCount:w,morphTextureStride:T,numSunLights:o.sun.length,numDirLights:o.directional.length,numPointLights:o.point.length,numSpotLights:o.spot.length,numSpotLightMaps:o.spotLightMap.length,numRectAreaLights:o.rectArea.length,numHemiLights:o.hemi.length,numSunLightShadows:o.sunShadowMap.length,numDirLightShadows:o.directionalShadowMap.length,numPointLightShadows:o.pointShadowMap.length,numSpotLightShadows:o.spotShadowMap.length,numSpotLightShadowsWithMaps:o.numSpotLightShadowsWithMaps,numLightProbes:o.numLightProbes,numLightProbeGrids:h.filter(e=>e.texture!==null).length,numClippingPlanes:a.numPlanes,numClipIntersection:a.numIntersection,dithering:i.dithering,shadowMapEnabled:e.shadowMap.enabled&&l.length>0,shadowMapType:e.shadowMap.type,toneMapping:Re,decodeVideoTexture:j&&i.map.isVideoTexture===!0&&Bt.getTransfer(i.map.colorSpace)===`srgb`,decodeVideoTextureEmissive:ue&&i.emissiveMap.isVideoTexture===!0&&Bt.getTransfer(i.emissiveMap.colorSpace)===`srgb`,premultipliedAlpha:i.premultipliedAlpha,doubleSided:i.side===2,flipSided:i.side===1,useDepthPacking:i.depthPacking>=0,depthPacking:i.depthPacking||0,index0AttributeName:i.index0AttributeName,extensionClipCullDistance:Le&&i.extensions.clipCullDistance===!0&&n.has(`WEBGL_clip_cull_distance`),extensionMultiDraw:(Le&&i.extensions.multiDraw===!0||ne)&&n.has(`WEBGL_multi_draw`),rendererExtensionParallelShaderCompile:n.has(`KHR_parallel_shader_compile`),customProgramCacheKey:i.customProgramCacheKey()};return ze.vertexUv1s=c.has(1),ze.vertexUv2s=c.has(2),ze.vertexUv3s=c.has(3),c.clear(),ze}function h(t){let n=[];if(t.shaderID?n.push(t.shaderID):(n.push(t.customVertexShaderID),n.push(t.customFragmentShaderID)),t.defines!==void 0)for(let e in t.defines)n.push(e),n.push(t.defines[e]);return t.isRawShaderMaterial===!1&&(g(n,t),_(n,t),n.push(e.outputColorSpace)),n.push(t.customProgramCacheKey),n.join()}function g(e,t){e.push(t.precision),e.push(t.outputColorSpace),e.push(t.envMapMode),e.push(t.envMapPMREM),e.push(t.envMapMaxLod),e.push(t.envMapSize),e.push(t.mapUv),e.push(t.alphaMapUv),e.push(t.lightMapUv),e.push(t.aoMapUv),e.push(t.bumpMapUv),e.push(t.normalMapUv),e.push(t.displacementMapUv),e.push(t.emissiveMapUv),e.push(t.metalnessMapUv),e.push(t.roughnessMapUv),e.push(t.anisotropyMapUv),e.push(t.clearcoatMapUv),e.push(t.clearcoatNormalMapUv),e.push(t.clearcoatRoughnessMapUv),e.push(t.diffuseRoughnessMapUv),e.push(t.iridescenceMapUv),e.push(t.iridescenceThicknessMapUv),e.push(t.sheenColorMapUv),e.push(t.sheenRoughnessMapUv),e.push(t.specularMapUv),e.push(t.specularColorMapUv),e.push(t.specularIntensityMapUv),e.push(t.transmissionMapUv),e.push(t.thicknessMapUv),e.push(t.combine),e.push(t.fogExp2),e.push(t.sizeAttenuation),e.push(t.morphTargetsCount),e.push(t.numSunLights),e.push(t.numDirLights),e.push(t.numPointLights),e.push(t.numSpotLights),e.push(t.numSpotLightMaps),e.push(t.numHemiLights),e.push(t.numRectAreaLights),e.push(t.numSunLightShadows),e.push(t.numDirLightShadows),e.push(t.numPointLightShadows),e.push(t.numSpotLightShadows),e.push(t.numSpotLightShadowsWithMaps),e.push(t.numLightProbes),e.push(t.numLightProbeGrids),e.push(t.shadowMapType),e.push(t.toneMapping),e.push(t.numClippingPlanes),e.push(t.numClipIntersection),e.push(t.depthPacking)}function _(e,t){o.disableAll(),t.instancing&&o.enable(0),t.instancingColor&&o.enable(1),t.instancingMorph&&o.enable(2),t.matcap&&o.enable(3),t.envMap&&o.enable(4),t.normalMapObjectSpace&&o.enable(5),t.normalMapTangentSpace&&o.enable(6),t.clearcoat&&o.enable(7),t.iridescence&&o.enable(8),t.alphaTest&&o.enable(9),t.vertexColors&&o.enable(10),t.vertexAlphas&&o.enable(11),t.vertexUv1s&&o.enable(12),t.vertexUv2s&&o.enable(13),t.vertexUv3s&&o.enable(14),t.vertexTangents&&o.enable(15),t.anisotropy&&o.enable(16),t.alphaHash&&o.enable(17),t.batching&&o.enable(18),t.dispersion&&o.enable(19),t.retroreflection&&o.enable(24),t.diffuseRoughness&&o.enable(25),t.batchingColor&&o.enable(20),t.gradientMap&&o.enable(21),t.packedNormalMap&&o.enable(22),t.vertexNormals&&o.enable(23),e.push(o.mask),o.disableAll(),t.fog&&o.enable(0),t.useFog&&o.enable(1),t.flatShading&&o.enable(2),t.logarithmicDepthBuffer&&o.enable(3),t.reversedDepthBuffer&&o.enable(4),t.skinning&&o.enable(5),t.morphTargets&&o.enable(6),t.morphNormals&&o.enable(7),t.morphColors&&o.enable(8),t.premultipliedAlpha&&o.enable(9),t.shadowMapEnabled&&o.enable(10),t.doubleSided&&o.enable(11),t.flipSided&&o.enable(12),t.useDepthPacking&&o.enable(13),t.dithering&&o.enable(14),t.transmission&&o.enable(15),t.sheen&&o.enable(16),t.opaque&&o.enable(17),t.pointsUvs&&o.enable(18),t.decodeVideoTexture&&o.enable(19),t.decodeVideoTextureEmissive&&o.enable(20),t.alphaToCoverage&&o.enable(21),t.numLightProbeGrids>0&&o.enable(22),t.hasPositionAttribute&&o.enable(23),e.push(o.mask)}function v(e){let t=f[e.type],n;if(t){let e=wo[t];n=pa.clone(e.uniforms)}else n=e.uniforms;return n}function y(t,n){let r=u.get(n);return r===void 0?(r=new Gc(e,n,t,i),l.push(r),u.set(n,r)):++r.usedTimes,r}function b(e){if(--e.usedTimes===0){let t=l.indexOf(e);l[t]=l[l.length-1],l.pop(),u.delete(e.cacheKey),e.destroy()}}function x(e){s.remove(e)}function S(){s.dispose()}return{getParameters:m,getProgramCacheKey:h,getUniforms:v,acquireProgram:y,releaseProgram:b,releaseShaderCache:x,programs:l,dispose:S}}function Zc(){let e=new WeakMap;function t(t){return e.has(t)}function n(t){let n=e.get(t);return n===void 0&&(n={},e.set(t,n)),n}function r(t){e.delete(t)}function i(t,n,r){e.get(t)[n]=r}function a(){e=new WeakMap}return{has:t,get:n,remove:r,update:i,dispose:a}}function Qc(e,t){return e.groupOrder===t.groupOrder?e.renderOrder===t.renderOrder?e.material.id===t.material.id?e.materialVariant===t.materialVariant?e.z===t.z?e.id-t.id:e.z-t.z:e.materialVariant-t.materialVariant:e.material.id-t.material.id:e.renderOrder-t.renderOrder:e.groupOrder-t.groupOrder}function $c(e,t){return e.groupOrder===t.groupOrder?e.renderOrder===t.renderOrder?e.z===t.z?e.id-t.id:t.z-e.z:e.renderOrder-t.renderOrder:e.groupOrder-t.groupOrder}function el(){let e=[],t=0,n=[],r=[],i=[];function a(){t=0,n.length=0,r.length=0,i.length=0}function o(e){let t=0;return e.isInstancedMesh&&(t+=2),e.isSkinnedMesh&&(t+=1),t}function s(n,r,i,a,s,c){let l=e[t];return l===void 0?(l={id:n.id,object:n,geometry:r,material:i,materialVariant:o(n),groupOrder:a,renderOrder:n.renderOrder,z:s,group:c},e[t]=l):(l.id=n.id,l.object=n,l.geometry=r,l.material=i,l.materialVariant=o(n),l.groupOrder=a,l.renderOrder=n.renderOrder,l.z=s,l.group=c),t++,l}function c(e,t,a,o,c,l,u){u.reversedDepth===!0&&(c=-c);let d=s(e,t,a,o,c,l);a.transmission>0?r.push(d):a.transparent===!0?i.push(d):n.push(d)}function l(e,t,a,o,c,l){let u=s(e,t,a,o,c,l);a.transmission>0?r.unshift(u):a.transparent===!0?i.unshift(u):n.unshift(u)}function u(e,t){n.length>1&&n.sort(e||Qc),r.length>1&&r.sort(t||$c),i.length>1&&i.sort(t||$c)}function d(){for(let n=t,r=e.length;n<r;n++){let t=e[n];if(t.id===null)break;t.id=null,t.object=null,t.geometry=null,t.material=null,t.group=null}}return{opaque:n,transmissive:r,transparent:i,init:a,push:c,unshift:l,finish:d,sort:u}}function tl(){let e=new WeakMap;function t(t,n){let r=e.get(t),i;return r===void 0?(i=new el,e.set(t,[i])):n>=r.length?(i=new el,r.push(i)):i=r[n],i}function n(){e=new WeakMap}return{get:t,dispose:n}}function nl(){let e={};return{get:function(t){if(e[t.id]!==void 0)return e[t.id];let n;switch(t.type){case`SunLight`:case`DirectionalLight`:n={direction:new V,color:new U};break;case`SpotLight`:n={position:new V,direction:new V,color:new U,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case`PointLight`:n={position:new V,color:new U,distance:0,decay:0};break;case`HemisphereLight`:n={direction:new V,skyColor:new U,groundColor:new U};break;case`RectAreaLight`:n={color:new U,position:new V,halfWidth:new V,halfHeight:new V}}return e[t.id]=n,n}}}function rl(){let e={};return{get:function(t){if(e[t.id]!==void 0)return e[t.id];let n;switch(t.type){case`SunLight`:case`DirectionalLight`:case`SpotLight`:n={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new B};break;case`PointLight`:n={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new B,shadowCameraNear:1,shadowCameraFar:1e3}}return e[t.id]=n,n}}}var il=0;function al(e,t){return(t.castShadow?2:0)-(e.castShadow?2:0)+ +!!t.map-!!e.map}function ol(e){let t=new nl,n=rl(),r={version:0,hash:{sunLength:-1,directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numSunShadows:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1,numLightProbes:-1},ambient:[0,0,0],probe:[],sun:[],sunShadow:[],sunShadowMap:[],sunShadowMatrix:[],sunShadowCascade:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0,numLightProbes:0};for(let e=0;e<9;e++)r.probe.push(new V);let i=new V,a=new nn,o=new nn;function s(i){let a=0,o=0,s=0;for(let e=0;e<9;e++)r.probe[e].set(0,0,0);let c=0,l=0,u=0,d=0,f=0,p=0,m=0,h=0,g=0,_=0,v=0,y=0,b=0,x=0;i.sort(al);for(let e=0,S=i.length;e<S;e++){let S=i[e],C=S.color,w=S.intensity,T=S.distance,E=null;if(S.shadow&&S.shadow.map&&(E=S.shadow.map.texture.format===1030?S.shadow.map.texture:S.shadow.map.depthTexture||S.shadow.map.texture),S.isAmbientLight)a+=C.r*w,o+=C.g*w,s+=C.b*w;else if(S.isLightProbe){for(let e=0;e<9;e++)r.probe[e].addScaledVector(S.sh.coefficients[e],w);x++}else if(S.isSunLight){let e=t.get(S);if(e.color.copy(S.color).multiplyScalar(S.intensity),S.castShadow){let e=S.shadow,t=n.get(S);t.shadowIntensity=e.intensity,t.shadowBias=e.bias,t.shadowNormalBias=e.normalBias,t.shadowRadius=e.radius,t.shadowMapSize.copy(e.mapSize).multiply(e.getFrameExtents()),r.sunShadow[l]=t,r.sunShadowMap[l]=E;let i=e.getViewportCount();for(let t=0;t<i;t++)r.sunShadowMatrix[u+t]=e.getMatrix(t),r.sunShadowCascade[u+t]=e._cascadeData[t];u+=i,l++}r.sun[c]=e,c++}else if(S.isDirectionalLight){let e=t.get(S);if(e.color.copy(S.color).multiplyScalar(S.intensity),S.castShadow){let e=S.shadow,t=n.get(S);t.shadowIntensity=e.intensity,t.shadowBias=e.bias,t.shadowNormalBias=e.normalBias,t.shadowRadius=e.radius,t.shadowMapSize=e.mapSize,r.directionalShadow[d]=t,r.directionalShadowMap[d]=E,r.directionalShadowMatrix[d]=S.shadow.matrix,g++}r.directional[d]=e,d++}else if(S.isSpotLight){let e=t.get(S);e.position.setFromMatrixPosition(S.matrixWorld),e.color.copy(C).multiplyScalar(w),e.distance=T,e.coneCos=Math.cos(S.angle),e.penumbraCos=Math.cos(S.angle*(1-S.penumbra)),e.decay=S.decay,r.spot[p]=e;let i=S.shadow;if(S.map&&(r.spotLightMap[y]=S.map,y++,i.updateMatrices(S),S.castShadow&&b++),r.spotLightMatrix[p]=i.matrix,S.castShadow){let e=n.get(S);e.shadowIntensity=i.intensity,e.shadowBias=i.bias,e.shadowNormalBias=i.normalBias,e.shadowRadius=i.radius,e.shadowMapSize=i.mapSize,r.spotShadow[p]=e,r.spotShadowMap[p]=E,v++}p++}else if(S.isRectAreaLight){let e=t.get(S);e.color.copy(C).multiplyScalar(w),e.halfWidth.set(S.width*.5,0,0),e.halfHeight.set(0,S.height*.5,0),r.rectArea[m]=e,m++}else if(S.isPointLight){let e=t.get(S);if(e.color.copy(S.color).multiplyScalar(S.intensity),e.distance=S.distance,e.decay=S.decay,S.castShadow){let e=S.shadow,t=n.get(S);t.shadowIntensity=e.intensity,t.shadowBias=e.bias,t.shadowNormalBias=e.normalBias,t.shadowRadius=e.radius,t.shadowMapSize=e.mapSize,t.shadowCameraNear=e.camera.near,t.shadowCameraFar=e.camera.far,r.pointShadow[f]=t,r.pointShadowMap[f]=E,r.pointShadowMatrix[f]=S.shadow.matrix,_++}r.point[f]=e,f++}else if(S.isHemisphereLight){let e=t.get(S);e.skyColor.copy(S.color).multiplyScalar(w),e.groundColor.copy(S.groundColor).multiplyScalar(w),r.hemi[h]=e,h++}}m>0&&(e.has(`OES_texture_float_linear`)===!0?(r.rectAreaLTC1=G.LTC_FLOAT_1,r.rectAreaLTC2=G.LTC_FLOAT_2):(r.rectAreaLTC1=G.LTC_HALF_1,r.rectAreaLTC2=G.LTC_HALF_2)),r.ambient[0]=a,r.ambient[1]=o,r.ambient[2]=s;let S=r.hash;(S.sunLength!==c||S.directionalLength!==d||S.pointLength!==f||S.spotLength!==p||S.rectAreaLength!==m||S.hemiLength!==h||S.numSunShadows!==l||S.numDirectionalShadows!==g||S.numPointShadows!==_||S.numSpotShadows!==v||S.numSpotMaps!==y||S.numLightProbes!==x)&&(r.sun.length=c,r.directional.length=d,r.spot.length=p,r.rectArea.length=m,r.point.length=f,r.hemi.length=h,r.sunShadow.length=l,r.sunShadowMap.length=l,r.sunShadowMatrix.length=u,r.sunShadowCascade.length=u,r.directionalShadow.length=g,r.directionalShadowMap.length=g,r.directionalShadowMatrix.length=g,r.pointShadow.length=_,r.pointShadowMap.length=_,r.pointShadowMatrix.length=_,r.spotShadow.length=v,r.spotShadowMap.length=v,r.spotLightMatrix.length=v+y-b,r.spotLightMap.length=y,r.numSpotLightShadowsWithMaps=b,r.numLightProbes=x,S.sunLength=c,S.directionalLength=d,S.pointLength=f,S.spotLength=p,S.rectAreaLength=m,S.hemiLength=h,S.numSunShadows=l,S.numDirectionalShadows=g,S.numPointShadows=_,S.numSpotShadows=v,S.numSpotMaps=y,S.numLightProbes=x,r.version=il++)}function c(e,t){let n=0,s=0,c=0,l=0,u=0,d=0,f=t.matrixWorldInverse;for(let t=0,p=e.length;t<p;t++){let p=e[t];if(p.isSunLight){let e=r.sun[n];e.direction.setFromMatrixPosition(p.matrixWorld),e.direction.transformDirection(f),n++}else if(p.isDirectionalLight){let e=r.directional[s];e.direction.setFromMatrixPosition(p.matrixWorld),i.setFromMatrixPosition(p.target.matrixWorld),e.direction.sub(i),e.direction.transformDirection(f),s++}else if(p.isSpotLight){let e=r.spot[l];e.position.setFromMatrixPosition(p.matrixWorld),e.position.applyMatrix4(f),e.direction.setFromMatrixPosition(p.matrixWorld),i.setFromMatrixPosition(p.target.matrixWorld),e.direction.sub(i),e.direction.transformDirection(f),l++}else if(p.isRectAreaLight){let e=r.rectArea[u];e.position.setFromMatrixPosition(p.matrixWorld),e.position.applyMatrix4(f),o.identity(),a.copy(p.matrixWorld),a.premultiply(f),o.extractRotation(a),e.halfWidth.set(p.width*.5,0,0),e.halfHeight.set(0,p.height*.5,0),e.halfWidth.applyMatrix4(o),e.halfHeight.applyMatrix4(o),u++}else if(p.isPointLight){let e=r.point[c];e.position.setFromMatrixPosition(p.matrixWorld),e.position.applyMatrix4(f),c++}else if(p.isHemisphereLight){let e=r.hemi[d];e.direction.setFromMatrixPosition(p.matrixWorld),e.direction.transformDirection(f),d++}}}return{setup:s,setupView:c,state:r}}function sl(e){let t=new ol(e),n=[],r=[],i=[];function a(e){u.camera=e,n.length=0,r.length=0,i.length=0}function o(e){e.isLightProbeGrid?i.push(e):n.push(e)}function s(e){r.push(e)}function c(){t.setup(n),i.sort((e,t)=>e.priority-t.priority||e.id-t.id)}function l(e){t.setupView(n,e)}let u={lightsArray:n,shadowsArray:r,lightProbeGridArray:i,camera:null,lights:t,transmissionRenderTarget:{},textureUnits:0};return{init:a,state:u,setupLights:c,setupLightsView:l,pushLight:o,pushShadow:s}}function cl(e){let t=new WeakMap;function n(n,r=0){let i=t.get(n),a;return i===void 0?(a=new sl(e),t.set(n,[a])):r>=i.length?(a=new sl(e),i.push(a)):a=i[r],a}function r(){t=new WeakMap}return{get:n,dispose:r}}var ll=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,ul=`uniform sampler2D shadow_pass;
uniform vec2 resolution;
uniform float radius;
void main() {
	const float samples = float( VSM_SAMPLES );
	float mean = 0.0;
	float squared_mean = 0.0;
	float uvStride = samples <= 1.0 ? 0.0 : 2.0 / ( samples - 1.0 );
	float uvStart = samples <= 1.0 ? 0.0 : - 1.0;
	for ( float i = 0.0; i < samples; i ++ ) {
		float uvOffset = uvStart + i * uvStride;
		#ifdef HORIZONTAL_PASS
			vec2 distribution = texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( uvOffset, 0.0 ) * radius ) / resolution ).rg;
			mean += distribution.x;
			squared_mean += distribution.y * distribution.y + distribution.x * distribution.x;
		#else
			float depth = texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( 0.0, uvOffset ) * radius ) / resolution ).r;
			mean += depth;
			squared_mean += depth * depth;
		#endif
	}
	mean = mean / samples;
	squared_mean = squared_mean / samples;
	float std_dev = sqrt( max( 0.0, squared_mean - mean * mean ) );
	gl_FragColor = vec4( mean, std_dev, 0.0, 1.0 );
}`,dl=[new V(1,0,0),new V(-1,0,0),new V(0,1,0),new V(0,-1,0),new V(0,0,1),new V(0,0,-1)],fl=[new V(0,-1,0),new V(0,-1,0),new V(0,0,1),new V(0,0,-1),new V(0,-1,0),new V(0,-1,0)],pl=new nn,ml=new V,hl=new V;function gl(e,t,n){let r=new Ai,i=new B,o=new B,s=new Zt,l=new va,u=new ya,d={},f=n.maxTextureSize,p={0:1,1:0,2:2},m=new ga({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new B},radius:{value:4}},vertexShader:ll,fragmentShader:ul}),h=m.clone();h.defines.HORIZONTAL_PASS=1;let y=new Nr;y.setAttribute(`position`,new vr(new Float32Array([-1,-1,.5,3,-1,.5,-1,3,.5]),3));let b=new Ci(y,m),x=this;this.enabled=!1,this.autoUpdate=!0,this.needsUpdate=!1,this.type=1;let S=this.type;this.render=function(t,n,l){if(x.enabled===!1||x.autoUpdate===!1&&x.needsUpdate===!1||t.length===0)return;this.type===2&&(L(`WebGLShadowMap: PCFSoftShadowMap has been removed. Using PCFShadowMap instead.`),this.type=1);let u=e.getRenderTarget(),d=e.getActiveCubeFace(),p=e.getActiveMipmapLevel(),m=e.state;m.setBlending(0),m.buffers.depth.getReversed()===!0?m.buffers.color.setClear(0,0,0,0):m.buffers.color.setClear(1,1,1,1),m.buffers.depth.setTest(!0),m.setScissorTest(!1);let h=S!==this.type;h&&n.traverse(function(e){e.material&&(Array.isArray(e.material)?e.material.forEach(e=>e.needsUpdate=!0):e.material.needsUpdate=!0)});for(let u=0,d=t.length;u<d;u++){let d=t[u],p=d.shadow;if(p===void 0){L(`WebGLShadowMap:`,d,`has no shadow.`);continue}if(p.autoUpdate===!1&&p.needsUpdate===!1)continue;i.copy(p.mapSize);let y=p.getFrameExtents();i.multiply(y),o.copy(p.mapSize),(i.x>f||i.y>f)&&(i.x>f&&(o.x=Math.floor(f/y.x),i.x=o.x*y.x,p.mapSize.x=o.x),i.y>f&&(o.y=Math.floor(f/y.y),i.y=o.y*y.y,p.mapSize.y=o.y));let b=e.state.buffers.depth.getReversed();if(p.camera._reversedDepth=b,p.map===null||h===!0){if(p.map!==null&&(p.map.depthTexture!==null&&(p.map.depthTexture.dispose(),p.map.depthTexture=null),p.map.dispose()),this.type===3){if(d.isPointLight){L(`WebGLShadowMap: VSM shadow maps are not supported for PointLights. Use PCF or BasicShadowMap instead.`);continue}p.map=new $t(i.x,i.y,{format:ee,type:v,minFilter:c,magFilter:c,generateMipmaps:!1}),p.map.texture.name=d.name+`.shadowMap`,p.map.depthTexture=new ta(i.x,i.y,_),p.map.depthTexture.name=d.name+`.shadowMapDepth`,p.map.depthTexture.format=D,p.map.depthTexture.compareFunction=null,p.map.depthTexture.minFilter=a,p.map.depthTexture.magFilter=a}else d.isPointLight?(p.map=new No(i.x),p.map.depthTexture=new na(i.x,g)):(p.map=new $t(i.x,i.y),p.map.depthTexture=new ta(i.x,i.y,g)),p.map.depthTexture.name=d.name+`.shadowMap`,p.map.depthTexture.format=D,this.type===1?(p.map.depthTexture.compareFunction=b?518:515,p.map.depthTexture.minFilter=c,p.map.depthTexture.magFilter=c):(p.map.depthTexture.compareFunction=null,p.map.depthTexture.minFilter=a,p.map.depthTexture.magFilter=a);p.camera.updateProjectionMatrix()}p.map.isWebGLCubeRenderTarget!==!0&&(p.map.width!==i.x||p.map.height!==i.y)&&p.map.setSize(i.x,i.y);let x=p.map.isWebGLCubeRenderTarget?6:p.getViewportCount();d.isPointLight!==!0&&p.updateMatrices(d,l);let S=p.camera.layers.mask&0xfffffffe?p.camera.layers:l.layers;for(let t=0;t<x;t++){let i=p.getCamera(t);if(d.isPointLight){let e=p.camera,n=p.matrix,r=d.distance||e.far;r!==e.far&&(e.far=r,e.updateProjectionMatrix()),ml.setFromMatrixPosition(d.matrixWorld),e.position.copy(ml),hl.copy(e.position),hl.add(dl[t]),e.up.copy(fl[t]),e.lookAt(hl),e.updateMatrixWorld(),n.makeTranslation(-ml.x,-ml.y,-ml.z),pl.multiplyMatrices(e.projectionMatrix,e.matrixWorldInverse),p._frustum.setFromProjectionMatrix(pl,e.coordinateSystem,e.reversedDepth)}if(p.map.isWebGLCubeRenderTarget)e.setRenderTarget(p.map,t),e.clear();else{t===0&&(e.setRenderTarget(p.map),e.clear());let n=p.getViewport(t);s.set(o.x*n.x,o.y*n.y,o.x*n.z,o.y*n.w),m.viewport(s)}r=p.getFrustum(t),T(n,l,i,d,S,this.type)}p.isPointLightShadow!==!0&&this.type===3&&C(p,l),p.needsUpdate=!1}S=this.type,x.needsUpdate=!1,e.setRenderTarget(u,d,p)};function C(n,r){let a=t.update(b);m.defines.VSM_SAMPLES!==n.blurSamples&&(m.defines.VSM_SAMPLES=n.blurSamples,h.defines.VSM_SAMPLES=n.blurSamples,m.needsUpdate=!0,h.needsUpdate=!0),n.mapPass===null?n.mapPass=new $t(i.x,i.y,{format:ee,type:v}):(n.mapPass.width!==n.map.width||n.mapPass.height!==n.map.height)&&n.mapPass.setSize(n.map.width,n.map.height),m.uniforms.shadow_pass.value=n.map.depthTexture,m.uniforms.resolution.value.set(n.map.width,n.map.height),m.uniforms.radius.value=n.radius,e.setRenderTarget(n.mapPass),e.clear(),e.renderBufferDirect(r,null,a,m,b,null),h.uniforms.shadow_pass.value=n.mapPass.texture,h.uniforms.resolution.value.set(n.map.width,n.map.height),h.uniforms.radius.value=n.radius,e.setRenderTarget(n.map),e.clear(),e.renderBufferDirect(r,null,a,h,b,null)}function w(t,n,r,i){let a=null,o=r.isPointLight===!0?t.customDistanceMaterial:t.customDepthMaterial;if(o!==void 0)a=o;else if(a=r.isPointLight===!0?u:l,e.localClippingEnabled&&n.clipShadows===!0&&Array.isArray(n.clippingPlanes)&&n.clippingPlanes.length!==0||n.displacementMap&&n.displacementScale!==0||n.alphaMap&&n.alphaTest>0||n.map&&n.alphaTest>0||n.alphaToCoverage===!0){let e=a.uuid,t=n.uuid,r=d[e];r===void 0&&(r={},d[e]=r);let i=r[t];i===void 0&&(i=a.clone(),r[t]=i,n.addEventListener(`dispose`,E)),a=i}if(a.visible=n.visible,a.wireframe=n.wireframe,i===3?a.side=n.shadowSide===null?n.side:n.shadowSide:a.side=n.shadowSide===null?p[n.side]:n.shadowSide,a.alphaMap=n.alphaMap,a.alphaTest=n.alphaToCoverage===!0?.5:n.alphaTest,a.map=n.map,a.clipShadows=n.clipShadows,a.clippingPlanes=n.clippingPlanes,a.clipIntersection=n.clipIntersection,a.displacementMap=n.displacementMap,a.displacementScale=n.displacementScale,a.displacementBias=n.displacementBias,a.wireframeLinewidth=n.wireframeLinewidth,a.linewidth=n.linewidth,r.isPointLight===!0&&a.isMeshDistanceMaterial===!0){let t=e.properties.get(a);t.light=r}return a}function T(n,i,a,o,s,c){if(n.visible===!1)return;if(n.layers.test(s)&&(n.isMesh||n.isLine||n.isPoints)&&(n.castShadow||n.receiveShadow&&c===3)&&(!n.frustumCulled||n.intersectsFrustum(r))){n.modelViewMatrix.multiplyMatrices(a.matrixWorldInverse,n.matrixWorld);let r=t.update(n),s=n.material;if(Array.isArray(s)){let t=r.groups;for(let l=0,u=t.length;l<u;l++){let u=t[l],d=s[u.materialIndex];if(d&&d.visible){let t=w(n,d,o,c);n.onBeforeShadow(e,n,i,a,r,t,u),e.renderBufferDirect(a,null,r,t,n,u),n.onAfterShadow(e,n,i,a,r,t,u)}}}else if(s.visible){let t=w(n,s,o,c);n.onBeforeShadow(e,n,i,a,r,t,null),e.renderBufferDirect(a,null,r,t,n,null),n.onAfterShadow(e,n,i,a,r,t,null)}}let l=n.children;for(let e=0,t=l.length;e<t;e++)T(l[e],i,a,o,s,c)}function E(e){e.target.removeEventListener(`dispose`,E);for(let t in d){let n=d[t],r=e.target.uuid;r in n&&(n[r].dispose(),delete n[r])}}}function _l(e,t){function n(){let t=!1,n=new Zt,r=null,i=new Zt(0,0,0,0);return{setMask:function(n){r!==n&&!t&&(e.colorMask(n,n,n,n),r=n)},setLocked:function(e){t=e},setClear:function(t,r,a,o,s){s===!0&&(t*=o,r*=o,a*=o),n.set(t,r,a,o),i.equals(n)===!1&&(e.clearColor(t,r,a,o),i.copy(n))},reset:function(){t=!1,r=null,i.set(-1,0,0,0)}}}function r(){let n=!1,r=!1,i=null,a=null,o=null;return{setReversed:function(e){if(r!==e){let n=t.get(`EXT_clip_control`);e?n.clipControlEXT(n.LOWER_LEFT_EXT,n.ZERO_TO_ONE_EXT):n.clipControlEXT(n.LOWER_LEFT_EXT,n.NEGATIVE_ONE_TO_ONE_EXT),r=e;let i=o;o=null,this.setClear(i)}},getReversed:function(){return r},setTest:function(t){t?N(e.DEPTH_TEST):de(e.DEPTH_TEST)},setMask:function(t){i!==t&&!n&&(e.depthMask(t),i=t)},setFunc:function(t){if(r&&(t=it[t]),a!==t){switch(t){case 0:e.depthFunc(e.NEVER);break;case 1:e.depthFunc(e.ALWAYS);break;case 2:e.depthFunc(e.LESS);break;case 3:e.depthFunc(e.LEQUAL);break;case 4:e.depthFunc(e.EQUAL);break;case 5:e.depthFunc(e.GEQUAL);break;case 6:e.depthFunc(e.GREATER);break;case 7:e.depthFunc(e.NOTEQUAL);break;default:e.depthFunc(e.LEQUAL)}a=t}},setLocked:function(e){n=e},setClear:function(t){o!==t&&(o=t,r&&(t=1-t),e.clearDepth(t))},reset:function(){n=!1,i=null,a=null,o=null,r=!1}}}function i(){let t=!1,n=null,r=null,i=null,a=null,o=null,s=null,c=null,l=null;return{setTest:function(n){t||(n?N(e.STENCIL_TEST):de(e.STENCIL_TEST))},setMask:function(r){n!==r&&!t&&(e.stencilMask(r),n=r)},setFunc:function(t,n,o){(r!==t||i!==n||a!==o)&&(e.stencilFunc(t,n,o),r=t,i=n,a=o)},setOp:function(t,n,r){(o!==t||s!==n||c!==r)&&(e.stencilOp(t,n,r),o=t,s=n,c=r)},setLocked:function(e){t=e},setClear:function(t){l!==t&&(e.clearStencil(t),l=t)},reset:function(){t=!1,n=null,r=null,i=null,a=null,o=null,s=null,c=null,l=null}}}let a=new n,o=new r,s=new i,c={},l=new WeakMap,u={},d={},f={},p=new WeakMap,m=[],h=null,g=!1,_=null,v=null,y=null,b=null,x=null,S=null,C=null,w=new U(0,0,0),T=0,E=!1,D=null,O=null,k=null,A=null,ee=null,te=e.getParameter(e.MAX_COMBINED_TEXTURE_IMAGE_UNITS),ne=!1,j=0,re=e.getParameter(e.VERSION);re.indexOf(`WebGL`)===-1?re.indexOf(`OpenGL ES`)!==-1&&(j=parseFloat(/^OpenGL ES (\d)/.exec(re)[1]),ne=j>=2):(j=parseFloat(/^WebGL (\d)/.exec(re)[1]),ne=j>=1);let M=null,ie={},ae=e.getParameter(e.SCISSOR_BOX),oe=e.getParameter(e.VIEWPORT),se=new Zt().fromArray(ae),ce=new Zt().fromArray(oe);function le(t,n,r,i){let a=new Uint8Array(4),o=e.createTexture();e.bindTexture(t,o),e.texParameteri(t,e.TEXTURE_MIN_FILTER,e.NEAREST),e.texParameteri(t,e.TEXTURE_MAG_FILTER,e.NEAREST);for(let o=0;o<r;o++)t===e.TEXTURE_3D||t===e.TEXTURE_2D_ARRAY?e.texImage3D(n,0,e.RGBA,1,1,i,0,e.RGBA,e.UNSIGNED_BYTE,a):e.texImage2D(n+o,0,e.RGBA,1,1,0,e.RGBA,e.UNSIGNED_BYTE,a);return o}let ue={};ue[e.TEXTURE_2D]=le(e.TEXTURE_2D,e.TEXTURE_2D,1),ue[e.TEXTURE_CUBE_MAP]=le(e.TEXTURE_CUBE_MAP,e.TEXTURE_CUBE_MAP_POSITIVE_X,6),ue[e.TEXTURE_2D_ARRAY]=le(e.TEXTURE_2D_ARRAY,e.TEXTURE_2D_ARRAY,1,1),ue[e.TEXTURE_3D]=le(e.TEXTURE_3D,e.TEXTURE_3D,1,1),a.setClear(0,0,0,1),o.setClear(1),s.setClear(0),N(e.DEPTH_TEST),o.setFunc(3),ye(!1),be(1),N(e.CULL_FACE),_e(0);function N(t){u[t]!==!0&&(e.enable(t),u[t]=!0)}function de(t){u[t]!==!1&&(e.disable(t),u[t]=!1)}function fe(t,n){return f[t]!==n&&(e.bindFramebuffer(t,n),f[t]=n,t===e.DRAW_FRAMEBUFFER&&(f[e.FRAMEBUFFER]=n),t===e.FRAMEBUFFER&&(f[e.DRAW_FRAMEBUFFER]=n),!0)}function pe(t,n){let r=m,i=!1;if(t){r=p.get(n),r===void 0&&(r=[],p.set(n,r));let a=t.textures;if(r.length!==a.length||r[0]!==e.COLOR_ATTACHMENT0){for(let t=0,n=a.length;t<n;t++)r[t]=e.COLOR_ATTACHMENT0+t;r.length=a.length,i=!0}}else r[0]!==e.BACK&&(r[0]=e.BACK,i=!0);i&&e.drawBuffers(r)}function me(t){return h!==t&&(e.useProgram(t),h=t,!0)}let he={100:e.FUNC_ADD,101:e.FUNC_SUBTRACT,102:e.FUNC_REVERSE_SUBTRACT};he[103]=e.MIN,he[104]=e.MAX;let ge={200:e.ZERO,201:e.ONE,202:e.SRC_COLOR,204:e.SRC_ALPHA,210:e.SRC_ALPHA_SATURATE,208:e.DST_COLOR,206:e.DST_ALPHA,203:e.ONE_MINUS_SRC_COLOR,205:e.ONE_MINUS_SRC_ALPHA,209:e.ONE_MINUS_DST_COLOR,207:e.ONE_MINUS_DST_ALPHA,211:e.CONSTANT_COLOR,212:e.ONE_MINUS_CONSTANT_COLOR,213:e.CONSTANT_ALPHA,214:e.ONE_MINUS_CONSTANT_ALPHA};function _e(t,n,r,i,a,o,s,c,l,u){if(t===0)g===!0&&(de(e.BLEND),g=!1);else if(g===!1&&(N(e.BLEND),g=!0),t!==5){if(t!==_||u!==E){if((v!==100||x!==100)&&(e.blendEquation(e.FUNC_ADD),v=100,x=100),u)switch(t){case 1:e.blendFuncSeparate(e.ONE,e.ONE_MINUS_SRC_ALPHA,e.ONE,e.ONE_MINUS_SRC_ALPHA);break;case 2:e.blendFunc(e.ONE,e.ONE);break;case 3:e.blendFuncSeparate(e.ZERO,e.ONE_MINUS_SRC_COLOR,e.ZERO,e.ONE);break;case 4:e.blendFuncSeparate(e.DST_COLOR,e.ONE_MINUS_SRC_ALPHA,e.ZERO,e.ONE);break;default:R(`WebGLState: Invalid blending: `,t)}else switch(t){case 1:e.blendFuncSeparate(e.SRC_ALPHA,e.ONE_MINUS_SRC_ALPHA,e.ONE,e.ONE_MINUS_SRC_ALPHA);break;case 2:e.blendFuncSeparate(e.SRC_ALPHA,e.ONE,e.ONE,e.ONE);break;case 3:R(`WebGLState: SubtractiveBlending requires material.premultipliedAlpha = true`);break;case 4:R(`WebGLState: MultiplyBlending requires material.premultipliedAlpha = true`);break;default:R(`WebGLState: Invalid blending: `,t)}y=null,b=null,S=null,C=null,w.set(0,0,0),T=0,_=t,E=u}}else a||=n,o||=r,s||=i,(n!==v||a!==x)&&(e.blendEquationSeparate(he[n],he[a]),v=n,x=a),(r!==y||i!==b||o!==S||s!==C)&&(e.blendFuncSeparate(ge[r],ge[i],ge[o],ge[s]),y=r,b=i,S=o,C=s),(c.equals(w)===!1||l!==T)&&(e.blendColor(c.r,c.g,c.b,l),w.copy(c),T=l),_=t,E=!1}function ve(t,n){t.side===2?de(e.CULL_FACE):N(e.CULL_FACE);let r=t.side===1;n&&(r=!r),ye(r),t.blending===1&&t.transparent===!1?_e(0):_e(t.blending,t.blendEquation,t.blendSrc,t.blendDst,t.blendEquationAlpha,t.blendSrcAlpha,t.blendDstAlpha,t.blendColor,t.blendAlpha,t.premultipliedAlpha),o.setFunc(t.depthFunc),o.setTest(t.depthTest),o.setMask(t.depthWrite),a.setMask(t.colorWrite);let i=t.stencilWrite;s.setTest(i),i&&(s.setMask(t.stencilWriteMask),s.setFunc(t.stencilFunc,t.stencilRef,t.stencilFuncMask),s.setOp(t.stencilFail,t.stencilZFail,t.stencilZPass)),Se(t.polygonOffset,t.polygonOffsetFactor,t.polygonOffsetUnits),t.alphaToCoverage===!0?N(e.SAMPLE_ALPHA_TO_COVERAGE):de(e.SAMPLE_ALPHA_TO_COVERAGE)}function ye(t){D!==t&&(t?e.frontFace(e.CW):e.frontFace(e.CCW),D=t)}function be(t){t===0?de(e.CULL_FACE):(N(e.CULL_FACE),t!==O&&(t===1?e.cullFace(e.BACK):t===2?e.cullFace(e.FRONT):e.cullFace(e.FRONT_AND_BACK))),O=t}function xe(t){t!==k&&(ne&&e.lineWidth(t),k=t)}function Se(t,n,r){t?(N(e.POLYGON_OFFSET_FILL),(A!==n||ee!==r)&&(A=n,ee=r,o.getReversed()&&(n=-n,r=-r),e.polygonOffset(n,r))):de(e.POLYGON_OFFSET_FILL)}function Ce(t){t?N(e.SCISSOR_TEST):de(e.SCISSOR_TEST)}function we(t){t===void 0&&(t=e.TEXTURE0+te-1),M!==t&&(e.activeTexture(t),M=t)}function Te(t,n,r){r===void 0&&(r=M===null?e.TEXTURE0+te-1:M);let i=ie[r];i===void 0&&(i={type:void 0,texture:void 0},ie[r]=i),(i.type!==t||i.texture!==n)&&(M!==r&&(e.activeTexture(r),M=r),e.bindTexture(t,n||ue[t]),i.type=t,i.texture=n)}function Ee(){let t=ie[M];t!==void 0&&t.type!==void 0&&(e.bindTexture(t.type,null),t.type=void 0,t.texture=void 0)}function De(){try{e.compressedTexImage2D(...arguments)}catch(e){R(`WebGLState:`,e)}}function Oe(){try{e.compressedTexImage3D(...arguments)}catch(e){R(`WebGLState:`,e)}}function ke(){try{e.texSubImage2D(...arguments)}catch(e){R(`WebGLState:`,e)}}function Ae(){try{e.texSubImage3D(...arguments)}catch(e){R(`WebGLState:`,e)}}function je(){try{e.compressedTexSubImage2D(...arguments)}catch(e){R(`WebGLState:`,e)}}function Me(){try{e.compressedTexSubImage3D(...arguments)}catch(e){R(`WebGLState:`,e)}}function Ne(){try{e.texStorage2D(...arguments)}catch(e){R(`WebGLState:`,e)}}function Pe(){try{e.texStorage3D(...arguments)}catch(e){R(`WebGLState:`,e)}}function Fe(){try{e.texImage2D(...arguments)}catch(e){R(`WebGLState:`,e)}}function P(){try{e.texImage3D(...arguments)}catch(e){R(`WebGLState:`,e)}}function Ie(t){return d[t]===void 0?e.getParameter(t):d[t]}function Le(t,n){d[t]!==n&&(e.pixelStorei(t,n),d[t]=n)}function Re(t){se.equals(t)===!1&&(e.scissor(t.x,t.y,t.z,t.w),se.copy(t))}function F(t){ce.equals(t)===!1&&(e.viewport(t.x,t.y,t.z,t.w),ce.copy(t))}function ze(t,n){let r=l.get(n);r===void 0&&(r=new WeakMap,l.set(n,r));let i=r.get(t);i===void 0&&(i=e.getUniformBlockIndex(n,t.name),e.uniformBlockBinding(n,i,i),r.set(t,i))}function I(t,n,r){let i=l.get(n).get(t);c[i]!==r&&(e.bindBufferBase(e.UNIFORM_BUFFER,i,r),c[i]=r)}function Be(){e.disable(e.BLEND),e.disable(e.CULL_FACE),e.disable(e.DEPTH_TEST),e.disable(e.POLYGON_OFFSET_FILL),e.disable(e.SCISSOR_TEST),e.disable(e.STENCIL_TEST),e.disable(e.SAMPLE_ALPHA_TO_COVERAGE),e.blendEquation(e.FUNC_ADD),e.blendFunc(e.ONE,e.ZERO),e.blendFuncSeparate(e.ONE,e.ZERO,e.ONE,e.ZERO),e.blendColor(0,0,0,0),e.colorMask(!0,!0,!0,!0),e.clearColor(0,0,0,0),e.depthMask(!0),e.depthFunc(e.LESS),o.setReversed(!1),e.clearDepth(1),e.stencilMask(0xffffffff),e.stencilFunc(e.ALWAYS,0,0xffffffff),e.stencilOp(e.KEEP,e.KEEP,e.KEEP),e.clearStencil(0),e.cullFace(e.BACK),e.frontFace(e.CCW),e.polygonOffset(0,0),e.activeTexture(e.TEXTURE0),e.bindFramebuffer(e.FRAMEBUFFER,null),e.bindFramebuffer(e.DRAW_FRAMEBUFFER,null),e.bindFramebuffer(e.READ_FRAMEBUFFER,null),e.useProgram(null),e.lineWidth(1),e.scissor(0,0,e.canvas.width,e.canvas.height),e.viewport(0,0,e.canvas.width,e.canvas.height),e.pixelStorei(e.PACK_ALIGNMENT,4),e.pixelStorei(e.UNPACK_ALIGNMENT,4),e.pixelStorei(e.UNPACK_FLIP_Y_WEBGL,!1),e.pixelStorei(e.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),e.pixelStorei(e.UNPACK_COLORSPACE_CONVERSION_WEBGL,e.BROWSER_DEFAULT_WEBGL),e.pixelStorei(e.PACK_ROW_LENGTH,0),e.pixelStorei(e.PACK_SKIP_PIXELS,0),e.pixelStorei(e.PACK_SKIP_ROWS,0),e.pixelStorei(e.UNPACK_ROW_LENGTH,0),e.pixelStorei(e.UNPACK_IMAGE_HEIGHT,0),e.pixelStorei(e.UNPACK_SKIP_PIXELS,0),e.pixelStorei(e.UNPACK_SKIP_ROWS,0),e.pixelStorei(e.UNPACK_SKIP_IMAGES,0),u={},d={},M=null,ie={},f={},c={},p=new WeakMap,m=[],h=null,g=!1,_=null,v=null,y=null,b=null,x=null,S=null,C=null,w=new U(0,0,0),T=0,E=!1,D=null,O=null,k=null,A=null,ee=null,se.set(0,0,e.canvas.width,e.canvas.height),ce.set(0,0,e.canvas.width,e.canvas.height),a.reset(),o.reset(),s.reset()}return{buffers:{color:a,depth:o,stencil:s},enable:N,disable:de,bindFramebuffer:fe,drawBuffers:pe,useProgram:me,setBlending:_e,setMaterial:ve,setFlipSided:ye,setCullFace:be,setLineWidth:xe,setPolygonOffset:Se,setScissorTest:Ce,activeTexture:we,bindTexture:Te,unbindTexture:Ee,compressedTexImage2D:De,compressedTexImage3D:Oe,texImage2D:Fe,texImage3D:P,pixelStorei:Le,getParameter:Ie,updateUBOMapping:ze,uniformBlockBinding:I,texStorage2D:Ne,texStorage3D:Pe,texSubImage2D:ke,texSubImage3D:Ae,compressedTexSubImage2D:je,compressedTexSubImage3D:Me,scissor:Re,viewport:F,reset:Be}}function vl(e,t,d,f,p,m,h){let g=t.has(`WEBGL_multisampled_render_to_texture`)?t.get(`WEBGL_multisampled_render_to_texture`):null,_=typeof navigator>`u`?!1:/OculusBrowser/g.test(navigator.userAgent),v=new B,y=new WeakMap,b=new Set,x,S=new WeakMap,C=new Set,w=new FinalizationRegistry(e=>C.delete(e)),T=!1;try{T=typeof OffscreenCanvas<`u`&&new OffscreenCanvas(1,1).getContext(`2d`)!==null}catch{}function E(e,t){return T?new OffscreenCanvas(e,t):Ze(`canvas`)}function D(e,t,n){let r=1,i=Me(e);if((i.width>n||i.height>n)&&(r=n/Math.max(i.width,i.height)),r<1){if(typeof HTMLImageElement<`u`&&e instanceof HTMLImageElement||typeof HTMLCanvasElement<`u`&&e instanceof HTMLCanvasElement||typeof ImageBitmap<`u`&&e instanceof ImageBitmap||typeof VideoFrame<`u`&&e instanceof VideoFrame){let n=Math.floor(r*i.width),a=Math.floor(r*i.height);x===void 0&&(x=E(n,a));let o=t?E(n,a):x;return o.width=n,o.height=a,o.getContext(`2d`).drawImage(e,0,0,n,a),L(`WebGLRenderer: Texture has been resized from (`+i.width+`x`+i.height+`) to (`+n+`x`+a+`).`),o}return`data`in e&&L(`WebGLRenderer: Image in DataTexture is too big (`+i.width+`x`+i.height+`).`),e}return e}function k(e){return e.generateMipmaps}function A(t){e.generateMipmap(t)}function ee(t){return t.isWebGLCubeRenderTarget?e.TEXTURE_CUBE_MAP:t.isWebGL3DRenderTarget?e.TEXTURE_3D:t.isWebGLArrayRenderTarget||t.isCompressedArrayTexture?e.TEXTURE_2D_ARRAY:e.TEXTURE_2D}function te(n,r,i,a,o,s=!1){if(n!==null){if(e[n]!==void 0)return e[n];L(`WebGLRenderer: Attempt to use non-existing WebGL internal format '`+n+`'`)}let c;a&&(c=t.get(`EXT_texture_norm16`),c||L(`WebGLRenderer: Unable to use normalized textures without EXT_texture_norm16 extension`));let l=r;if(r===e.RED&&(i===e.FLOAT&&(l=e.R32F),i===e.HALF_FLOAT&&(l=e.R16F),i===e.UNSIGNED_BYTE&&(l=e.R8),i===e.UNSIGNED_SHORT&&c&&(l=c.R16_EXT),i===e.SHORT&&c&&(l=c.R16_SNORM_EXT)),r===e.RED_INTEGER&&(i===e.UNSIGNED_BYTE&&(l=e.R8UI),i===e.UNSIGNED_SHORT&&(l=e.R16UI),i===e.UNSIGNED_INT&&(l=e.R32UI),i===e.BYTE&&(l=e.R8I),i===e.SHORT&&(l=e.R16I),i===e.INT&&(l=e.R32I)),r===e.RG&&(i===e.FLOAT&&(l=e.RG32F),i===e.HALF_FLOAT&&(l=e.RG16F),i===e.UNSIGNED_BYTE&&(l=e.RG8),i===e.UNSIGNED_SHORT&&c&&(l=c.RG16_EXT),i===e.SHORT&&c&&(l=c.RG16_SNORM_EXT)),r===e.RG_INTEGER&&(i===e.UNSIGNED_BYTE&&(l=e.RG8UI),i===e.UNSIGNED_SHORT&&(l=e.RG16UI),i===e.UNSIGNED_INT&&(l=e.RG32UI),i===e.BYTE&&(l=e.RG8I),i===e.SHORT&&(l=e.RG16I),i===e.INT&&(l=e.RG32I)),r===e.RGB_INTEGER&&(i===e.UNSIGNED_BYTE&&(l=e.RGB8UI),i===e.UNSIGNED_SHORT&&(l=e.RGB16UI),i===e.UNSIGNED_INT&&(l=e.RGB32UI),i===e.BYTE&&(l=e.RGB8I),i===e.SHORT&&(l=e.RGB16I),i===e.INT&&(l=e.RGB32I)),r===e.RGBA_INTEGER&&(i===e.UNSIGNED_BYTE&&(l=e.RGBA8UI),i===e.UNSIGNED_SHORT&&(l=e.RGBA16UI),i===e.UNSIGNED_INT&&(l=e.RGBA32UI),i===e.BYTE&&(l=e.RGBA8I),i===e.SHORT&&(l=e.RGBA16I),i===e.INT&&(l=e.RGBA32I)),r===e.RGB&&(i===e.UNSIGNED_SHORT&&c&&(l=c.RGB16_EXT),i===e.SHORT&&c&&(l=c.RGB16_SNORM_EXT),i===e.UNSIGNED_INT_5_9_9_9_REV&&(l=e.RGB9_E5),i===e.UNSIGNED_INT_10F_11F_11F_REV&&(l=e.R11F_G11F_B10F)),r===e.RGBA){let t=s?Ue:Bt.getTransfer(o);i===e.FLOAT&&(l=e.RGBA32F),i===e.HALF_FLOAT&&(l=e.RGBA16F),i===e.UNSIGNED_BYTE&&(l=t===`srgb`?e.SRGB8_ALPHA8:e.RGBA8),i===e.UNSIGNED_SHORT&&c&&(l=c.RGBA16_EXT),i===e.SHORT&&c&&(l=c.RGBA16_SNORM_EXT),i===e.UNSIGNED_SHORT_4_4_4_4&&(l=e.RGBA4),i===e.UNSIGNED_SHORT_5_5_5_1&&(l=e.RGB5_A1)}return(l===e.R16F||l===e.R32F||l===e.RG16F||l===e.RG32F||l===e.RGBA16F||l===e.RGBA32F)&&t.get(`EXT_color_buffer_float`),l}function ne(t,n){let r;return t?n===null||n===1014||n===1020?r=e.DEPTH24_STENCIL8:n===1015?r=e.DEPTH32F_STENCIL8:n===1012&&(r=e.DEPTH24_STENCIL8,L(`DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.`)):n===null||n===1014||n===1020?r=e.DEPTH_COMPONENT24:n===1015?r=e.DEPTH_COMPONENT32F:n===1012&&(r=e.DEPTH_COMPONENT16),r}function j(e,t){return k(e)===!0||e.isFramebufferTexture&&e.minFilter!==1003&&e.minFilter!==1006?Math.log2(Math.max(t.width,t.height))+1:e.mipmaps.length>0?e.mipmaps.length:e.isCompressedTexture&&Array.isArray(e.image)?t.mipmaps.length:1}function re(e){let t=new WeakRef(e);f.get(e).__ref=t,C.add(t),w.register(e,t,t)}function M(e){let t=f.get(e).__ref;t!==void 0&&(C.delete(t),w.unregister(t))}function ie(e){oe(e.target)}function ae(e){se(e.target)}function oe(e){e.removeEventListener(`dispose`,ie),M(e),ce(e),e.isVideoTexture&&y.delete(e),e.isHTMLTexture&&b.delete(e)}function se(e){e.removeEventListener(`dispose`,ae),M(e),ue(e)}function ce(e){let t=f.get(e);if(t.__webglInit===void 0)return;let n=e.source,r=S.get(n);if(r){let i=r[t.__cacheKey];i.usedTimes--,i.usedTimes===0&&le(e),Object.keys(r).length===0&&S.delete(n)}f.remove(e)}function le(t){let n=f.get(t);e.deleteTexture(n.__webglTexture);let r=t.source,i=S.get(r);delete i[n.__cacheKey],h.memory.textures--}function ue(t){let n=f.get(t);n.__depthDisposeCallback&&n.__depthDisposeCallback();let r=t.depthTexture;if(r&&r.renderTarget===t&&oe(r),t.isWebGLCubeRenderTarget)for(let t=0;t<6;t++){if(Array.isArray(n.__webglFramebuffer[t]))for(let r=0;r<n.__webglFramebuffer[t].length;r++)e.deleteFramebuffer(n.__webglFramebuffer[t][r]);else e.deleteFramebuffer(n.__webglFramebuffer[t]);n.__webglDepthbuffer&&e.deleteRenderbuffer(n.__webglDepthbuffer[t])}else{if(Array.isArray(n.__webglFramebuffer))for(let t=0;t<n.__webglFramebuffer.length;t++)e.deleteFramebuffer(n.__webglFramebuffer[t]);else e.deleteFramebuffer(n.__webglFramebuffer);if(n.__webglDepthbuffer&&e.deleteRenderbuffer(n.__webglDepthbuffer),n.__webglMultisampledFramebuffer&&e.deleteFramebuffer(n.__webglMultisampledFramebuffer),n.__webglColorRenderbuffer)for(let t=0;t<n.__webglColorRenderbuffer.length;t++)n.__webglColorRenderbuffer[t]&&e.deleteRenderbuffer(n.__webglColorRenderbuffer[t]);n.__webglDepthRenderbuffer&&e.deleteRenderbuffer(n.__webglDepthRenderbuffer)}let i=t.textures;for(let t=0,n=i.length;t<n;t++){let n=f.get(i[t]);n.__webglTexture&&(e.deleteTexture(n.__webglTexture),h.memory.textures--),f.remove(i[t])}f.remove(t)}let N=0;function de(e){let t=[];return t.push(e.wrapS),t.push(e.wrapT),t.push(e.wrapR||0),t.push(e.magFilter),t.push(e.minFilter),t.push(e.anisotropy),t.push(e.internalFormat),t.push(e.format),t.push(e.type),t.push(e.generateMipmaps),t.push(e.mipmapsAutoUpdate),t.push(e.premultiplyAlpha),t.push(e.flipY),t.push(e.unpackAlignment),t.push(e.colorSpace),t.join()}function fe(t,n){let r=f.get(t);if(t.isVideoTexture&&Ae(t),t.isRenderTargetTexture===!1&&t.isExternalTexture!==!0&&t.version>0&&r.__version!==t.version){let e=t.image;if(e===null)L(`WebGLRenderer: Texture marked for update but no image data found.`);else if(e.complete===!1)L(`WebGLRenderer: Texture marked for update but image is incomplete`);else{xe(r,t,n);return}}else t.isExternalTexture&&(r.__webglTexture=t.sourceTexture?t.sourceTexture:null);d.bindTexture(e.TEXTURE_2D,r.__webglTexture,e.TEXTURE0+n)}function pe(t,n){let r=f.get(t);t.version>0&&r.__version!==t.version?Se(r,t,n):d.bindTexture(e.TEXTURE_CUBE_MAP,r.__webglTexture,e.TEXTURE0+n)}let me={[n]:e.REPEAT,[r]:e.CLAMP_TO_EDGE,[i]:e.MIRRORED_REPEAT},he={[a]:e.NEAREST,[o]:e.NEAREST_MIPMAP_NEAREST,[s]:e.NEAREST_MIPMAP_LINEAR,[c]:e.LINEAR,[l]:e.LINEAR_MIPMAP_NEAREST,[u]:e.LINEAR_MIPMAP_LINEAR},ge={512:e.NEVER,519:e.ALWAYS,513:e.LESS,515:e.LEQUAL,514:e.EQUAL,518:e.GEQUAL,516:e.GREATER,517:e.NOTEQUAL};function _e(n,r){if(r.type===1015&&t.has(`OES_texture_float_linear`)===!1&&(r.magFilter===1006||r.magFilter===1007||r.magFilter===1005||r.magFilter===1008||r.minFilter===1006||r.minFilter===1007||r.minFilter===1005||r.minFilter===1008)&&L(`WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device.`),e.texParameteri(n,e.TEXTURE_WRAP_S,me[r.wrapS]),e.texParameteri(n,e.TEXTURE_WRAP_T,me[r.wrapT]),(n===e.TEXTURE_3D||n===e.TEXTURE_2D_ARRAY)&&e.texParameteri(n,e.TEXTURE_WRAP_R,me[r.wrapR]),e.texParameteri(n,e.TEXTURE_MAG_FILTER,he[r.magFilter]),e.texParameteri(n,e.TEXTURE_MIN_FILTER,he[r.minFilter]),r.compareFunction&&(e.texParameteri(n,e.TEXTURE_COMPARE_MODE,e.COMPARE_REF_TO_TEXTURE),e.texParameteri(n,e.TEXTURE_COMPARE_FUNC,ge[r.compareFunction])),t.has(`EXT_texture_filter_anisotropic`)===!0){if(r.magFilter===1003||r.minFilter!==1005&&r.minFilter!==1008||r.type===1015&&t.has(`OES_texture_float_linear`)===!1)return;if(r.anisotropy>1||f.get(r).__currentAnisotropy){let i=t.get(`EXT_texture_filter_anisotropic`);e.texParameterf(n,i.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(r.anisotropy,p.getMaxAnisotropy())),f.get(r).__currentAnisotropy=r.anisotropy}}}function ve(t,n){let r=!1;t.__webglInit===void 0&&(t.__webglInit=!0,n.addEventListener(`dispose`,ie),re(n));let i=n.source,a=S.get(i);a===void 0&&(a={},S.set(i,a));let o=de(n);if(o!==t.__cacheKey){a[o]===void 0&&(a[o]={texture:e.createTexture(),usedTimes:0},h.memory.textures++,r=!0),a[o].usedTimes++;let i=a[t.__cacheKey];i!==void 0&&(a[t.__cacheKey].usedTimes--,i.usedTimes===0&&le(n)),t.__cacheKey=o,t.__webglTexture=a[o].texture}return r}function ye(e,t,n){return Math.floor(Math.floor(e/n)/t)}function be(t,n,r,i){let a=t.updateRanges;if(a.length===0)d.texSubImage2D(e.TEXTURE_2D,0,0,0,n.width,n.height,r,i,n.data);else{a.sort((e,t)=>e.start-t.start);let o=0;for(let e=1;e<a.length;e++){let t=a[o],r=a[e],i=t.start+t.count,s=ye(r.start,n.width,4),c=ye(t.start,n.width,4);r.start<=i+1&&s===c&&ye(r.start+r.count-1,n.width,4)===s?t.count=Math.max(t.count,r.start+r.count-t.start):(++o,a[o]=r)}a.length=o+1;let s=d.getParameter(e.UNPACK_ROW_LENGTH),c=d.getParameter(e.UNPACK_SKIP_PIXELS),l=d.getParameter(e.UNPACK_SKIP_ROWS);d.pixelStorei(e.UNPACK_ROW_LENGTH,n.width);for(let t=0,o=a.length;t<o;t++){let o=a[t],s=Math.floor(o.start/4),c=Math.ceil(o.count/4),l=s%n.width,u=Math.floor(s/n.width),f=c;d.pixelStorei(e.UNPACK_SKIP_PIXELS,l),d.pixelStorei(e.UNPACK_SKIP_ROWS,u),d.texSubImage2D(e.TEXTURE_2D,0,l,u,f,1,r,i,n.data)}t.clearUpdateRanges(),d.pixelStorei(e.UNPACK_ROW_LENGTH,s),d.pixelStorei(e.UNPACK_SKIP_PIXELS,c),d.pixelStorei(e.UNPACK_SKIP_ROWS,l)}}function xe(t,n,r){let i=e.TEXTURE_2D;(n.isDataArrayTexture||n.isCompressedArrayTexture)&&(i=e.TEXTURE_2D_ARRAY),n.isData3DTexture&&(i=e.TEXTURE_3D);let a=ve(t,n),o=n.source;d.bindTexture(i,t.__webglTexture,e.TEXTURE0+r);let s=f.get(o);if(o.version!==s.__version||a===!0){if(d.activeTexture(e.TEXTURE0+r),!(typeof ImageBitmap<`u`&&n.image instanceof ImageBitmap)){let t=Bt.getPrimaries(Bt.workingColorSpace),r=n.colorSpace===``?null:Bt.getPrimaries(n.colorSpace),i=n.colorSpace===``||t===r?e.NONE:e.BROWSER_DEFAULT_WEBGL;d.pixelStorei(e.UNPACK_FLIP_Y_WEBGL,n.flipY),d.pixelStorei(e.UNPACK_PREMULTIPLY_ALPHA_WEBGL,n.premultiplyAlpha),d.pixelStorei(e.UNPACK_COLORSPACE_CONVERSION_WEBGL,i)}d.pixelStorei(e.UNPACK_ALIGNMENT,n.unpackAlignment);let t=D(n.image,!1,p.maxTextureSize);t=je(n,t);let c=m.convert(n.format,n.colorSpace),l=m.convert(n.type),u=te(n.internalFormat,c,l,n.normalized,n.colorSpace,n.isVideoTexture);_e(i,n);let f,h=n.mipmaps,g=n.isVideoTexture!==!0,_=s.__version===void 0||a===!0,v=o.dataReady,y=j(n,t);if(n.isDepthTexture)u=ne(n.format===O,n.type),_&&(g?d.texStorage2D(e.TEXTURE_2D,1,u,t.width,t.height):d.texImage2D(e.TEXTURE_2D,0,u,t.width,t.height,0,c,l,null));else if(n.isDataTexture){if(h.length>0){g&&_&&d.texStorage2D(e.TEXTURE_2D,y,u,h[0].width,h[0].height);for(let t=0,n=h.length;t<n;t++)f=h[t],g?v&&d.texSubImage2D(e.TEXTURE_2D,t,0,0,f.width,f.height,c,l,f.data):d.texImage2D(e.TEXTURE_2D,t,u,f.width,f.height,0,c,l,f.data);n.generateMipmaps=!1}else g?(_&&d.texStorage2D(e.TEXTURE_2D,y,u,t.width,t.height),v&&be(n,t,c,l)):d.texImage2D(e.TEXTURE_2D,0,u,t.width,t.height,0,c,l,t.data)}else if(n.isCompressedTexture){if(n.isCompressedArrayTexture){g&&_&&d.texStorage3D(e.TEXTURE_2D_ARRAY,y,u,h[0].width,h[0].height,t.depth);for(let r=0,i=h.length;r<i;r++)if(f=h[r],n.format!==1023){if(c!==null){if(g){if(v){if(n.layerUpdates.size>0){let t=bo(f.width,f.height,n.format,n.type);for(let i of n.layerUpdates){let n=f.data.subarray(i*t/f.data.BYTES_PER_ELEMENT,(i+1)*t/f.data.BYTES_PER_ELEMENT);d.compressedTexSubImage3D(e.TEXTURE_2D_ARRAY,r,0,0,i,f.width,f.height,1,c,n)}}else d.compressedTexSubImage3D(e.TEXTURE_2D_ARRAY,r,0,0,0,f.width,f.height,t.depth,c,f.data)}}else d.compressedTexImage3D(e.TEXTURE_2D_ARRAY,r,u,f.width,f.height,t.depth,0,f.data,0,0)}else L(`WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()`)}else g?v&&d.texSubImage3D(e.TEXTURE_2D_ARRAY,r,0,0,0,f.width,f.height,t.depth,c,l,f.data):d.texImage3D(e.TEXTURE_2D_ARRAY,r,u,f.width,f.height,t.depth,0,c,l,f.data);n.layerUpdates.size>0&&n.clearLayerUpdates()}else{g&&_&&d.texStorage2D(e.TEXTURE_2D,y,u,h[0].width,h[0].height);for(let t=0,r=h.length;t<r;t++)f=h[t],n.format===1023?g?v&&d.texSubImage2D(e.TEXTURE_2D,t,0,0,f.width,f.height,c,l,f.data):d.texImage2D(e.TEXTURE_2D,t,u,f.width,f.height,0,c,l,f.data):c===null?L(`WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()`):g?v&&d.compressedTexSubImage2D(e.TEXTURE_2D,t,0,0,f.width,f.height,c,f.data):d.compressedTexImage2D(e.TEXTURE_2D,t,u,f.width,f.height,0,f.data)}}else if(n.isDataArrayTexture){if(g){if(_&&d.texStorage3D(e.TEXTURE_2D_ARRAY,y,u,t.width,t.height,t.depth),v){if(n.layerUpdates.size>0){let r=bo(t.width,t.height,n.format,n.type);for(let i of n.layerUpdates){let n=t.data.subarray(i*r/t.data.BYTES_PER_ELEMENT,(i+1)*r/t.data.BYTES_PER_ELEMENT);d.texSubImage3D(e.TEXTURE_2D_ARRAY,0,0,0,i,t.width,t.height,1,c,l,n)}n.clearLayerUpdates()}else d.texSubImage3D(e.TEXTURE_2D_ARRAY,0,0,0,0,t.width,t.height,t.depth,c,l,t.data)}}else d.texImage3D(e.TEXTURE_2D_ARRAY,0,u,t.width,t.height,t.depth,0,c,l,t.data)}else if(n.isData3DTexture)g?(_&&d.texStorage3D(e.TEXTURE_3D,y,u,t.width,t.height,t.depth),v&&d.texSubImage3D(e.TEXTURE_3D,0,0,0,0,t.width,t.height,t.depth,c,l,t.data)):d.texImage3D(e.TEXTURE_3D,0,u,t.width,t.height,t.depth,0,c,l,t.data);else if(n.isFramebufferTexture){if(_){if(g)d.texStorage2D(e.TEXTURE_2D,y,u,t.width,t.height);else{let n=t.width,r=t.height;for(let t=0;t<y;t++)d.texImage2D(e.TEXTURE_2D,t,u,n,r,0,c,l,null),n>>=1,r>>=1}}}else if(n.isHTMLTexture){if(`texElementImage2D`in e){let r=e.canvas;if(r.hasAttribute(`layoutsubtree`)||r.setAttribute(`layoutsubtree`,`true`),t.parentNode!==r){r.appendChild(t),b.add(n),r.onpaint=e=>{let t=e.changedElements;for(let e of b)t.includes(e.image)&&(e.needsUpdate=!0)},r.requestPaint();return}if(e.texElementImage2D.length===3)e.texElementImage2D(e.TEXTURE_2D,e.RGBA8,t);else{let n=e.RGBA,r=e.RGBA,i=e.UNSIGNED_BYTE;e.texElementImage2D(e.TEXTURE_2D,0,n,r,i,t)}e.texParameteri(e.TEXTURE_2D,e.TEXTURE_MIN_FILTER,e.LINEAR),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_WRAP_S,e.CLAMP_TO_EDGE),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_WRAP_T,e.CLAMP_TO_EDGE)}}else if(h.length>0){if(g&&_){let t=Me(h[0]);d.texStorage2D(e.TEXTURE_2D,y,u,t.width,t.height)}for(let t=0,n=h.length;t<n;t++)f=h[t],g?v&&d.texSubImage2D(e.TEXTURE_2D,t,0,0,c,l,f):d.texImage2D(e.TEXTURE_2D,t,u,c,l,f);n.generateMipmaps=!1}else if(g){if(_){let n=Me(t);d.texStorage2D(e.TEXTURE_2D,y,u,n.width,n.height)}v&&d.texSubImage2D(e.TEXTURE_2D,0,0,0,c,l,t)}else d.texImage2D(e.TEXTURE_2D,0,u,c,l,t);k(n)&&n.mipmapsAutoUpdate===!0&&A(i),s.__version=o.version,n.onUpdate&&n.onUpdate(n)}t.__version=n.version}function Se(t,n,r){if(n.image.length!==6)return;let i=ve(t,n),a=n.source;d.bindTexture(e.TEXTURE_CUBE_MAP,t.__webglTexture,e.TEXTURE0+r);let o=f.get(a);if(a.version!==o.__version||i===!0){d.activeTexture(e.TEXTURE0+r);let t=Bt.getPrimaries(Bt.workingColorSpace),s=n.colorSpace===``?null:Bt.getPrimaries(n.colorSpace),c=n.colorSpace===``||t===s?e.NONE:e.BROWSER_DEFAULT_WEBGL;d.pixelStorei(e.UNPACK_FLIP_Y_WEBGL,n.flipY),d.pixelStorei(e.UNPACK_PREMULTIPLY_ALPHA_WEBGL,n.premultiplyAlpha),d.pixelStorei(e.UNPACK_ALIGNMENT,n.unpackAlignment),d.pixelStorei(e.UNPACK_COLORSPACE_CONVERSION_WEBGL,c);let l=n.isCompressedTexture||n.image[0].isCompressedTexture,u=n.image[0]&&n.image[0].isDataTexture,f=[];for(let e=0;e<6;e++)!l&&!u?f[e]=D(n.image[e],!0,p.maxCubemapSize):f[e]=u?n.image[e].image:n.image[e],f[e]=je(n,f[e]);let h=f[0],g=m.convert(n.format,n.colorSpace),_=m.convert(n.type),v=te(n.internalFormat,g,_,n.normalized,n.colorSpace),y=n.isVideoTexture!==!0,b=o.__version===void 0||i===!0,x=a.dataReady,S=j(n,h);_e(e.TEXTURE_CUBE_MAP,n);let C;if(n.isDepthTexture){if(v=ne(n.format===O,n.type),b){if(y)d.texStorage2D(e.TEXTURE_CUBE_MAP,1,v,h.width,h.height);else for(let t=0;t<6;t++)d.texImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,0,v,h.width,h.height,0,g,_,null)}}else if(l){y&&b&&d.texStorage2D(e.TEXTURE_CUBE_MAP,S,v,h.width,h.height);for(let t=0;t<6;t++){C=f[t].mipmaps;for(let r=0;r<C.length;r++){let i=C[r];n.format===1023?y?x&&d.texSubImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,r,0,0,i.width,i.height,g,_,i.data):d.texImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,r,v,i.width,i.height,0,g,_,i.data):g===null?L(`WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()`):y?x&&d.compressedTexSubImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,r,0,0,i.width,i.height,g,i.data):d.compressedTexImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,r,v,i.width,i.height,0,i.data)}}}else{if(C=n.mipmaps,y&&b){C.length>0&&S++;let t=Me(f[0]);d.texStorage2D(e.TEXTURE_CUBE_MAP,S,v,t.width,t.height)}for(let t=0;t<6;t++)if(u){y?x&&d.texSubImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,0,0,0,f[t].width,f[t].height,g,_,f[t].data):d.texImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,0,v,f[t].width,f[t].height,0,g,_,f[t].data);for(let n=0;n<C.length;n++){let r=C[n].image[t].image;y?x&&d.texSubImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,n+1,0,0,r.width,r.height,g,_,r.data):d.texImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,n+1,v,r.width,r.height,0,g,_,r.data)}}else{y?x&&d.texSubImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,0,0,0,g,_,f[t]):d.texImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,0,v,g,_,f[t]);for(let n=0;n<C.length;n++){let r=C[n];y?x&&d.texSubImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,n+1,0,0,g,_,r.image[t]):d.texImage2D(e.TEXTURE_CUBE_MAP_POSITIVE_X+t,n+1,v,g,_,r.image[t])}}}k(n)&&n.mipmapsAutoUpdate===!0&&A(e.TEXTURE_CUBE_MAP),o.__version=a.version,n.onUpdate&&n.onUpdate(n)}t.__version=n.version}function Ce(t,n,r,i,a,o){let s=m.convert(r.format,r.colorSpace),c=m.convert(r.type),l=te(r.internalFormat,s,c,r.normalized,r.colorSpace),u=f.get(n),p=f.get(r);if(p.__renderTarget=n,!u.__hasExternalTextures){let t=Math.max(1,n.width>>o),r=Math.max(1,n.height>>o);a===e.TEXTURE_3D||a===e.TEXTURE_2D_ARRAY?d.texImage3D(a,o,l,t,r,n.depth,0,s,c,null):d.texImage2D(a,o,l,t,r,0,s,c,null)}d.bindFramebuffer(e.FRAMEBUFFER,t),ke(n)?g.framebufferTexture2DMultisampleEXT(e.FRAMEBUFFER,i,a,p.__webglTexture,0,Oe(n)):(a===e.TEXTURE_2D||a>=e.TEXTURE_CUBE_MAP_POSITIVE_X&&a<=e.TEXTURE_CUBE_MAP_NEGATIVE_Z)&&e.framebufferTexture2D(e.FRAMEBUFFER,i,a,p.__webglTexture,o),d.bindFramebuffer(e.FRAMEBUFFER,null)}function we(t,n,r){if(e.bindRenderbuffer(e.RENDERBUFFER,t),n.depthBuffer){let i=n.depthTexture,a=i&&i.isDepthTexture?i.type:null,o=ne(n.stencilBuffer,a),s=n.stencilBuffer?e.DEPTH_STENCIL_ATTACHMENT:e.DEPTH_ATTACHMENT;ke(n)?g.renderbufferStorageMultisampleEXT(e.RENDERBUFFER,Oe(n),o,n.width,n.height):r?e.renderbufferStorageMultisample(e.RENDERBUFFER,Oe(n),o,n.width,n.height):e.renderbufferStorage(e.RENDERBUFFER,o,n.width,n.height),e.framebufferRenderbuffer(e.FRAMEBUFFER,s,e.RENDERBUFFER,t)}else{let t=n.textures;for(let i=0;i<t.length;i++){let a=t[i],o=m.convert(a.format,a.colorSpace),s=m.convert(a.type),c=te(a.internalFormat,o,s,a.normalized,a.colorSpace);ke(n)?g.renderbufferStorageMultisampleEXT(e.RENDERBUFFER,Oe(n),c,n.width,n.height):r?e.renderbufferStorageMultisample(e.RENDERBUFFER,Oe(n),c,n.width,n.height):e.renderbufferStorage(e.RENDERBUFFER,c,n.width,n.height)}}e.bindRenderbuffer(e.RENDERBUFFER,null)}function Te(t,n,r){let i=n.isWebGLCubeRenderTarget===!0;if(d.bindFramebuffer(e.FRAMEBUFFER,t),!(n.depthTexture&&n.depthTexture.isDepthTexture))throw Error(`THREE.WebGLTextures: renderTarget.depthTexture must be an instance of THREE.DepthTexture.`);let a=f.get(n.depthTexture);a.__renderTarget=n;let o=i?n.depthTexture.image[0]:n.depthTexture.image;a.__webglTexture&&o.width===n.width&&o.height===n.height||(o.width=n.width,o.height=n.height,n.depthTexture.needsUpdate=!0),i?pe(n.depthTexture,0):fe(n.depthTexture,0);let s=a.__webglTexture,c=Oe(n),l=i?e.TEXTURE_CUBE_MAP_POSITIVE_X+r:e.TEXTURE_2D,u=n.depthTexture.format===1027?e.DEPTH_STENCIL_ATTACHMENT:e.DEPTH_ATTACHMENT;if(n.depthTexture.format===1026)ke(n)?g.framebufferTexture2DMultisampleEXT(e.FRAMEBUFFER,u,l,s,0,c):e.framebufferTexture2D(e.FRAMEBUFFER,u,l,s,0);else if(n.depthTexture.format===1027)ke(n)?g.framebufferTexture2DMultisampleEXT(e.FRAMEBUFFER,u,l,s,0,c):e.framebufferTexture2D(e.FRAMEBUFFER,u,l,s,0);else throw Error(`THREE.WebGLTextures: Unknown depthTexture format.`)}function Ee(t){let n=f.get(t),r=t.isWebGLCubeRenderTarget===!0;if(n.__boundDepthTexture!==t.depthTexture){let e=t.depthTexture;if(n.__depthDisposeCallback&&n.__depthDisposeCallback(),e){let t=()=>{delete n.__boundDepthTexture,delete n.__depthDisposeCallback,e.removeEventListener(`dispose`,t)};e.addEventListener(`dispose`,t),n.__depthDisposeCallback=t}n.__boundDepthTexture=e}if(t.depthTexture&&!n.__autoAllocateDepthBuffer){if(r)for(let e=0;e<6;e++)Te(n.__webglFramebuffer[e],t,e);else t.texture.mipmaps.length>0?Te(n.__webglFramebuffer[0],t,0):Te(n.__webglFramebuffer,t,0)}else if(r){n.__webglDepthbuffer=[];for(let r=0;r<6;r++)if(d.bindFramebuffer(e.FRAMEBUFFER,n.__webglFramebuffer[r]),n.__webglDepthbuffer[r]===void 0)n.__webglDepthbuffer[r]=e.createRenderbuffer(),we(n.__webglDepthbuffer[r],t,!1);else{let i=t.stencilBuffer?e.DEPTH_STENCIL_ATTACHMENT:e.DEPTH_ATTACHMENT,a=n.__webglDepthbuffer[r];e.bindRenderbuffer(e.RENDERBUFFER,a),e.framebufferRenderbuffer(e.FRAMEBUFFER,i,e.RENDERBUFFER,a)}}else if(t.texture.mipmaps.length>0?d.bindFramebuffer(e.FRAMEBUFFER,n.__webglFramebuffer[0]):d.bindFramebuffer(e.FRAMEBUFFER,n.__webglFramebuffer),n.__webglDepthbuffer===void 0)n.__webglDepthbuffer=e.createRenderbuffer(),we(n.__webglDepthbuffer,t,!1);else{let r=t.stencilBuffer?e.DEPTH_STENCIL_ATTACHMENT:e.DEPTH_ATTACHMENT,i=n.__webglDepthbuffer;e.bindRenderbuffer(e.RENDERBUFFER,i),e.framebufferRenderbuffer(e.FRAMEBUFFER,r,e.RENDERBUFFER,i)}d.bindFramebuffer(e.FRAMEBUFFER,null)}let De=[];function Oe(e){return Math.min(p.maxSamples,e.samples)}function ke(e){let n=f.get(e);return e.samples>0&&t.has(`WEBGL_multisampled_render_to_texture`)===!0&&n.__useRenderToTexture!==!1}function Ae(e){let t=h.render.frame;y.get(e)!==t&&(y.set(e,t),e.update())}function je(e,t){let n=e.colorSpace,r=e.format,i=e.type;return e.isCompressedTexture===!0||e.isVideoTexture===!0||n!==`srgb-linear`&&n!==``&&(Bt.getTransfer(n)===`srgb`?(r!==1023||i!==1009)&&L(`WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType.`):R(`WebGLTextures: Unsupported texture color space:`,n)),t}function Me(e){return typeof HTMLImageElement<`u`&&e instanceof HTMLImageElement?(v.width=e.naturalWidth||e.width,v.height=e.naturalHeight||e.height):typeof VideoFrame<`u`&&e instanceof VideoFrame?(v.width=e.displayWidth,v.height=e.displayHeight):(v.width=e.width,v.height=e.height),v}this.allocateTextureUnit=function(){let e=N;return e>=p.maxTextures&&L(`WebGLTextures: Trying to use `+(e+1)+` texture units while this GPU supports only `+p.maxTextures),N+=1,e},this.resetTextureUnits=function(){N=0},this.getTextureUnits=function(){return N},this.setTextureUnits=function(e){N=e},this.setTexture2D=fe,this.setTexture2DArray=function(t,n){let r=f.get(t);t.isRenderTargetTexture===!1&&t.version>0&&r.__version!==t.version?xe(r,t,n):(t.isExternalTexture&&(r.__webglTexture=t.sourceTexture?t.sourceTexture:null),d.bindTexture(e.TEXTURE_2D_ARRAY,r.__webglTexture,e.TEXTURE0+n))},this.setTexture3D=function(t,n){let r=f.get(t);t.isRenderTargetTexture===!1&&t.version>0&&r.__version!==t.version?xe(r,t,n):d.bindTexture(e.TEXTURE_3D,r.__webglTexture,e.TEXTURE0+n)},this.setTextureCube=pe,this.rebindTextures=function(t,n,r){let i=f.get(t);n!==void 0&&Ce(i.__webglFramebuffer,t,t.texture,e.COLOR_ATTACHMENT0,e.TEXTURE_2D,0),r!==void 0&&Ee(t)},this.setupRenderTarget=function(t){let n=t.texture,r=f.get(t),i=f.get(n);t.addEventListener(`dispose`,ae),re(t);let a=t.textures,o=t.isWebGLCubeRenderTarget===!0,s=a.length>1;if(s||(i.__webglTexture===void 0&&(i.__webglTexture=e.createTexture()),i.__version=n.version,h.memory.textures++),o){r.__webglFramebuffer=[];for(let t=0;t<6;t++)if(n.mipmaps.length>0){r.__webglFramebuffer[t]=[];for(let i=0;i<n.mipmaps.length;i++)r.__webglFramebuffer[t][i]=e.createFramebuffer()}else r.__webglFramebuffer[t]=e.createFramebuffer()}else{if(n.mipmaps.length>0){r.__webglFramebuffer=[];for(let t=0;t<n.mipmaps.length;t++)r.__webglFramebuffer[t]=e.createFramebuffer()}else r.__webglFramebuffer=e.createFramebuffer();if(s)for(let t=0,n=a.length;t<n;t++){let n=f.get(a[t]);n.__webglTexture===void 0&&(n.__webglTexture=e.createTexture(),h.memory.textures++)}if(t.samples>0&&ke(t)===!1){r.__webglMultisampledFramebuffer=e.createFramebuffer(),r.__webglColorRenderbuffer=[],d.bindFramebuffer(e.FRAMEBUFFER,r.__webglMultisampledFramebuffer);for(let n=0;n<a.length;n++){let i=a[n];r.__webglColorRenderbuffer[n]=e.createRenderbuffer(),e.bindRenderbuffer(e.RENDERBUFFER,r.__webglColorRenderbuffer[n]);let o=m.convert(i.format,i.colorSpace),s=m.convert(i.type),c=te(i.internalFormat,o,s,i.normalized,i.colorSpace,t.isXRRenderTarget===!0),l=Oe(t);e.renderbufferStorageMultisample(e.RENDERBUFFER,l,c,t.width,t.height),e.framebufferRenderbuffer(e.FRAMEBUFFER,e.COLOR_ATTACHMENT0+n,e.RENDERBUFFER,r.__webglColorRenderbuffer[n])}e.bindRenderbuffer(e.RENDERBUFFER,null),t.depthBuffer&&(r.__webglDepthRenderbuffer=e.createRenderbuffer(),we(r.__webglDepthRenderbuffer,t,!0)),d.bindFramebuffer(e.FRAMEBUFFER,null)}}if(o){d.bindTexture(e.TEXTURE_CUBE_MAP,i.__webglTexture),_e(e.TEXTURE_CUBE_MAP,n);for(let i=0;i<6;i++)if(n.mipmaps.length>0)for(let a=0;a<n.mipmaps.length;a++)Ce(r.__webglFramebuffer[i][a],t,n,e.COLOR_ATTACHMENT0,e.TEXTURE_CUBE_MAP_POSITIVE_X+i,a);else Ce(r.__webglFramebuffer[i],t,n,e.COLOR_ATTACHMENT0,e.TEXTURE_CUBE_MAP_POSITIVE_X+i,0);k(n)?A(e.TEXTURE_CUBE_MAP):n.mipmaps.length>0&&e.texParameteri(e.TEXTURE_CUBE_MAP,e.TEXTURE_MAX_LEVEL,n.mipmaps.length-1),d.unbindTexture()}else if(s){for(let n=0,i=a.length;n<i;n++){let i=a[n],o=f.get(i),s=e.TEXTURE_2D;(t.isWebGL3DRenderTarget||t.isWebGLArrayRenderTarget)&&(s=t.isWebGL3DRenderTarget?e.TEXTURE_3D:e.TEXTURE_2D_ARRAY),d.bindTexture(s,o.__webglTexture),_e(s,i),Ce(r.__webglFramebuffer,t,i,e.COLOR_ATTACHMENT0+n,s,0),k(i)&&A(s)}d.unbindTexture()}else{let a=e.TEXTURE_2D;if((t.isWebGL3DRenderTarget||t.isWebGLArrayRenderTarget)&&(a=t.isWebGL3DRenderTarget?e.TEXTURE_3D:e.TEXTURE_2D_ARRAY),d.bindTexture(a,i.__webglTexture),_e(a,n),n.mipmaps.length>0)for(let i=0;i<n.mipmaps.length;i++)Ce(r.__webglFramebuffer[i],t,n,e.COLOR_ATTACHMENT0,a,i);else Ce(r.__webglFramebuffer,t,n,e.COLOR_ATTACHMENT0,a,0);k(n)?A(a):n.mipmaps.length>0&&e.texParameteri(a,e.TEXTURE_MAX_LEVEL,n.mipmaps.length-1),d.unbindTexture()}t.depthBuffer&&Ee(t)},this.updateRenderTargetMipmap=function(e){let t=e.textures;for(let n=0,r=t.length;n<r;n++){let r=t[n];if(k(r)&&r.mipmapsAutoUpdate===!0){let t=ee(e),n=f.get(r).__webglTexture;d.bindTexture(t,n),A(t),d.unbindTexture()}}},this.updateMultisampleRenderTarget=function(t){if(t.samples>0){if(ke(t)===!1){let n=t.textures,r=t.width,i=t.height,a=e.COLOR_BUFFER_BIT,o=t.stencilBuffer?e.DEPTH_STENCIL_ATTACHMENT:e.DEPTH_ATTACHMENT,s=f.get(t),c=n.length>1;if(c)for(let t=0;t<n.length;t++)d.bindFramebuffer(e.FRAMEBUFFER,s.__webglMultisampledFramebuffer),e.framebufferRenderbuffer(e.FRAMEBUFFER,e.COLOR_ATTACHMENT0+t,e.RENDERBUFFER,null),d.bindFramebuffer(e.FRAMEBUFFER,s.__webglFramebuffer),e.framebufferTexture2D(e.DRAW_FRAMEBUFFER,e.COLOR_ATTACHMENT0+t,e.TEXTURE_2D,null,0);d.bindFramebuffer(e.READ_FRAMEBUFFER,s.__webglMultisampledFramebuffer),t.texture.mipmaps.length>0?d.bindFramebuffer(e.DRAW_FRAMEBUFFER,s.__webglFramebuffer[0]):d.bindFramebuffer(e.DRAW_FRAMEBUFFER,s.__webglFramebuffer);for(let l=0;l<n.length;l++){if(t.resolveDepthBuffer&&(t.depthBuffer&&(a|=e.DEPTH_BUFFER_BIT),t.stencilBuffer&&t.resolveStencilBuffer&&(a|=e.STENCIL_BUFFER_BIT)),c){e.framebufferRenderbuffer(e.READ_FRAMEBUFFER,e.COLOR_ATTACHMENT0,e.RENDERBUFFER,s.__webglColorRenderbuffer[l]);let t=f.get(n[l]).__webglTexture;e.framebufferTexture2D(e.DRAW_FRAMEBUFFER,e.COLOR_ATTACHMENT0,e.TEXTURE_2D,t,0)}e.blitFramebuffer(0,0,r,i,0,0,r,i,a,e.NEAREST),_===!0&&(De.length=0,De.push(e.COLOR_ATTACHMENT0+l),t.depthBuffer&&t.storeMultisampledDepthBuffer===!1&&De.push(o),e.invalidateFramebuffer(e.READ_FRAMEBUFFER,De))}if(d.bindFramebuffer(e.READ_FRAMEBUFFER,null),d.bindFramebuffer(e.DRAW_FRAMEBUFFER,null),c)for(let t=0;t<n.length;t++){d.bindFramebuffer(e.FRAMEBUFFER,s.__webglMultisampledFramebuffer),e.framebufferRenderbuffer(e.FRAMEBUFFER,e.COLOR_ATTACHMENT0+t,e.RENDERBUFFER,s.__webglColorRenderbuffer[t]);let r=f.get(n[t]).__webglTexture;d.bindFramebuffer(e.FRAMEBUFFER,s.__webglFramebuffer),e.framebufferTexture2D(e.DRAW_FRAMEBUFFER,e.COLOR_ATTACHMENT0+t,e.TEXTURE_2D,r,0)}d.bindFramebuffer(e.DRAW_FRAMEBUFFER,s.__webglMultisampledFramebuffer)}else if(t.depthBuffer&&t.storeMultisampledDepthBuffer===!1&&_){let n=t.stencilBuffer?e.DEPTH_STENCIL_ATTACHMENT:e.DEPTH_ATTACHMENT;e.invalidateFramebuffer(e.DRAW_FRAMEBUFFER,[n])}}},this.setupDepthRenderbuffer=Ee,this.setupFrameBufferTexture=Ce,this.useMultisampledRTT=ke,this.dispose=function(){for(let e of C){let t=e.deref();t!==void 0&&(t.isRenderTarget===!0?se(t):oe(t))}C.clear(),b.clear()}}function yl(e,t){function n(n,r=``){let i,a=Bt.getTransfer(r);if(n===1009)return e.UNSIGNED_BYTE;if(n===1017)return e.UNSIGNED_SHORT_4_4_4_4;if(n===1018)return e.UNSIGNED_SHORT_5_5_5_1;if(n===35902)return e.UNSIGNED_INT_5_9_9_9_REV;if(n===35899)return e.UNSIGNED_INT_10F_11F_11F_REV;if(n===1010)return e.BYTE;if(n===1011)return e.SHORT;if(n===1012)return e.UNSIGNED_SHORT;if(n===1013)return e.INT;if(n===1014)return e.UNSIGNED_INT;if(n===1015)return e.FLOAT;if(n===1016)return e.HALF_FLOAT;if(n===1021)return e.ALPHA;if(n===1022)return e.RGB;if(n===1023)return e.RGBA;if(n===1026)return e.DEPTH_COMPONENT;if(n===1027)return e.DEPTH_STENCIL;if(n===1028)return e.RED;if(n===1029)return e.RED_INTEGER;if(n===1030)return e.RG;if(n===1031)return e.RG_INTEGER;if(n===1033)return e.RGBA_INTEGER;if(n===33776||n===33777||n===33778||n===33779){if(a===`srgb`){if(i=t.get(`WEBGL_compressed_texture_s3tc_srgb`),i!==null){if(n===33776)return i.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(n===33777)return i.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(n===33778)return i.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(n===33779)return i.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null}else if(i=t.get(`WEBGL_compressed_texture_s3tc`),i!==null){if(n===33776)return i.COMPRESSED_RGB_S3TC_DXT1_EXT;if(n===33777)return i.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(n===33778)return i.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(n===33779)return i.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null}if(n===35840||n===35841||n===35842||n===35843){if(i=t.get(`WEBGL_compressed_texture_pvrtc`),i!==null){if(n===35840)return i.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(n===35841)return i.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(n===35842)return i.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(n===35843)return i.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null}if(n===36196||n===37492||n===37496||n===37488||n===37489||n===37490||n===37491){if(i=t.get(`WEBGL_compressed_texture_etc`),i!==null){if(n===36196||n===37492)return a===`srgb`?i.COMPRESSED_SRGB8_ETC2:i.COMPRESSED_RGB8_ETC2;if(n===37496)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:i.COMPRESSED_RGBA8_ETC2_EAC;if(n===37488)return i.COMPRESSED_R11_EAC;if(n===37489)return i.COMPRESSED_SIGNED_R11_EAC;if(n===37490)return i.COMPRESSED_RG11_EAC;if(n===37491)return i.COMPRESSED_SIGNED_RG11_EAC}else return null}if(n===37808||n===37809||n===37810||n===37811||n===37812||n===37813||n===37814||n===37815||n===37816||n===37817||n===37818||n===37819||n===37820||n===37821){if(i=t.get(`WEBGL_compressed_texture_astc`),i!==null){if(n===37808)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:i.COMPRESSED_RGBA_ASTC_4x4_KHR;if(n===37809)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:i.COMPRESSED_RGBA_ASTC_5x4_KHR;if(n===37810)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:i.COMPRESSED_RGBA_ASTC_5x5_KHR;if(n===37811)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:i.COMPRESSED_RGBA_ASTC_6x5_KHR;if(n===37812)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:i.COMPRESSED_RGBA_ASTC_6x6_KHR;if(n===37813)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:i.COMPRESSED_RGBA_ASTC_8x5_KHR;if(n===37814)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:i.COMPRESSED_RGBA_ASTC_8x6_KHR;if(n===37815)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:i.COMPRESSED_RGBA_ASTC_8x8_KHR;if(n===37816)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:i.COMPRESSED_RGBA_ASTC_10x5_KHR;if(n===37817)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:i.COMPRESSED_RGBA_ASTC_10x6_KHR;if(n===37818)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:i.COMPRESSED_RGBA_ASTC_10x8_KHR;if(n===37819)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:i.COMPRESSED_RGBA_ASTC_10x10_KHR;if(n===37820)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:i.COMPRESSED_RGBA_ASTC_12x10_KHR;if(n===37821)return a===`srgb`?i.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:i.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null}if(n===36492||n===36494||n===36495){if(i=t.get(`EXT_texture_compression_bptc`),i!==null){if(n===36492)return a===`srgb`?i.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:i.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(n===36494)return i.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(n===36495)return i.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null}if(n===36283||n===36284||n===36285||n===36286){if(i=t.get(`EXT_texture_compression_rgtc`),i!==null){if(n===36283)return i.COMPRESSED_RED_RGTC1_EXT;if(n===36284)return i.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(n===36285)return i.COMPRESSED_RED_GREEN_RGTC2_EXT;if(n===36286)return i.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null}return n===1020?e.UNSIGNED_INT_24_8:e[n]===void 0?null:e[n]}return{convert:n}}var bl=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,xl=`
uniform sampler2DArray depthColor;
uniform float depthWidth;
uniform float depthHeight;

void main() {

	vec2 coord = vec2( gl_FragCoord.x / depthWidth, gl_FragCoord.y / depthHeight );

	if ( coord.x >= 1.0 ) {

		gl_FragDepth = texture( depthColor, vec3( coord.x - 1.0, coord.y, 1 ) ).r;

	} else {

		gl_FragDepth = texture( depthColor, vec3( coord.x, coord.y, 0 ) ).r;

	}

}`,Sl=class{constructor(){this.texture=null,this.mesh=null,this.depthNear=0,this.depthFar=0}init(e,t){if(this.texture===null){let n=new ra(e.texture);(e.depthNear!==t.depthNear||e.depthFar!==t.depthFar)&&(this.depthNear=e.depthNear,this.depthFar=e.depthFar),this.texture=n}}getMesh(e){if(this.texture!==null&&this.mesh===null){let t=e.cameras[0].viewport,n=new ga({vertexShader:bl,fragmentShader:xl,uniforms:{depthColor:{value:this.texture},depthWidth:{value:t.z},depthHeight:{value:t.w}}});this.mesh=new Ci(new oa(20,20),n)}return this.mesh}reset(){this.texture=null,this.mesh=null}getDepthTexture(){return this.texture}},Cl=class extends at{constructor(e,t){super();let n=this,r=null,i=1,a=null,o=`local-floor`,s=1,c=null,l=null,u=null,f=null,p=null,m=null,h=typeof XRWebGLBinding<`u`,_=new Sl,v={},y=t.getContextAttributes(),b=null,S=null,C=[],w=[],T=new B,k=null,A=null,ee=new qa;ee.viewport=new Zt;let te=new qa;te.viewport=new Zt;let ne=[ee,te],j=new Qa,re=null,M=null;this.cameraAutoUpdate=!0,this.enabled=!1,this.isPresenting=!1,this.getController=function(e){let t=C[e];return t===void 0&&(t=new Nn,C[e]=t),t.getTargetRaySpace()},this.getControllerGrip=function(e){let t=C[e];return t===void 0&&(t=new Nn,C[e]=t),t.getGripSpace()},this.getHand=function(e){let t=C[e];return t===void 0&&(t=new Nn,C[e]=t),t.getHandSpace()};function ie(e){let t=w.indexOf(e.inputSource);if(t===-1)return;let n=C[t];n!==void 0&&(n.update(e.inputSource,e.frame,c||a),n.dispatchEvent({type:e.type,data:e.inputSource}))}function ae(){r.removeEventListener(`select`,ie),r.removeEventListener(`selectstart`,ie),r.removeEventListener(`selectend`,ie),r.removeEventListener(`squeeze`,ie),r.removeEventListener(`squeezestart`,ie),r.removeEventListener(`squeezeend`,ie),r.removeEventListener(`end`,ae),r.removeEventListener(`inputsourceschange`,oe);for(let e=0;e<C.length;e++){let t=w[e];t!==null&&(w[e]=null,C[e].disconnect(t))}re=null,M=null,_.reset();for(let e in v)delete v[e];if(e.setRenderTarget(b),p=null,f=null,u=null,r=null,S=null,N.stop(),n.isPresenting=!1,e.setPixelRatio(k),e.setSize(T.width,T.height,!1),A!==null){let e=A.camera;e.fov=A.fov,e.zoom=A.zoom,e.updateProjectionMatrix(),A=null}n.dispatchEvent({type:`sessionend`})}this.setFramebufferScaleFactor=function(e){i=e,n.isPresenting===!0&&L(`WebXRManager: Cannot change framebuffer scale while presenting.`)},this.setReferenceSpaceType=function(e){o=e,n.isPresenting===!0&&L(`WebXRManager: Cannot change reference space type while presenting.`)},this.getReferenceSpace=function(){return c||a},this.setReferenceSpace=function(e){c=e},this.getBaseLayer=function(){return f===null?p:f},this.getBinding=function(){return u===null&&h&&(u=new XRWebGLBinding(r,t)),u},this.getFrame=function(){return m},this.getSession=function(){return r},this.setSession=async function(l){if(r=l,r!==null){if(b=e.getRenderTarget(),r.addEventListener(`select`,ie),r.addEventListener(`selectstart`,ie),r.addEventListener(`selectend`,ie),r.addEventListener(`squeeze`,ie),r.addEventListener(`squeezestart`,ie),r.addEventListener(`squeezeend`,ie),r.addEventListener(`end`,ae),r.addEventListener(`inputsourceschange`,oe),y.xrCompatible!==!0&&await t.makeXRCompatible(),k=e.getPixelRatio(),e.getSize(T),h&&`createProjectionLayer`in XRWebGLBinding.prototype){let n=null,a=null,o=null;y.depth&&(o=y.stencil?t.DEPTH24_STENCIL8:t.DEPTH_COMPONENT24,n=y.stencil?O:D,a=y.stencil?x:g);let s={colorFormat:t.RGBA8,depthFormat:o,scaleFactor:i};u=this.getBinding(),f=u.createProjectionLayer(s),r.updateRenderState({layers:[f]}),e.setPixelRatio(1),e.setSize(f.textureWidth,f.textureHeight,!1),S=new $t(f.textureWidth,f.textureHeight,{format:E,type:d,depthTexture:new ta(f.textureWidth,f.textureHeight,a,void 0,void 0,void 0,void 0,void 0,void 0,n),stencilBuffer:y.stencil,colorSpace:e.outputColorSpace,samples:y.antialias?4:0,resolveDepthBuffer:f.ignoreDepthValues===!1,resolveStencilBuffer:f.ignoreDepthValues===!1,storeMultisampledDepthBuffer:f.ignoreDepthValues===!1,storeMultisampledStencilBuffer:f.ignoreDepthValues===!1})}else{let n={antialias:y.antialias,alpha:!0,depth:y.depth,stencil:y.stencil,framebufferScaleFactor:i};p=new XRWebGLLayer(r,t,n),r.updateRenderState({baseLayer:p}),e.setPixelRatio(1),e.setSize(p.framebufferWidth,p.framebufferHeight,!1),S=new $t(p.framebufferWidth,p.framebufferHeight,{format:E,type:d,colorSpace:e.outputColorSpace,stencilBuffer:y.stencil,resolveDepthBuffer:p.ignoreDepthValues===!1,resolveStencilBuffer:p.ignoreDepthValues===!1,storeMultisampledDepthBuffer:p.ignoreDepthValues===!1,storeMultisampledStencilBuffer:p.ignoreDepthValues===!1})}S.isXRRenderTarget=!0,this.setFoveation(s),c=null,a=await r.requestReferenceSpace(o),N.setContext(r),N.start(),n.isPresenting=!0,n.dispatchEvent({type:`sessionstart`})}},this.getEnvironmentBlendMode=function(){if(r!==null)return r.environmentBlendMode},this.getDepthTexture=function(){return _.getDepthTexture()};function oe(e){for(let t=0;t<e.removed.length;t++){let n=e.removed[t],r=w.indexOf(n);r>=0&&(w[r]=null,C[r].disconnect(n))}for(let t=0;t<e.added.length;t++){let n=e.added[t],r=w.indexOf(n);if(r===-1){for(let e=0;e<C.length;e++)if(e>=w.length){w.push(n),r=e;break}else if(w[e]===null){w[e]=n,r=e;break}if(r===-1)break}let i=C[r];i&&i.connect(n)}}function se(e,t){t===null?e.matrixWorld.copy(e.matrix):e.matrixWorld.multiplyMatrices(t.matrixWorld,e.matrix),e.matrixWorldInverse.copy(e.matrixWorld).invert()}this.updateCamera=function(e){if(r===null)return;let t=e.near,n=e.far;_.texture!==null&&(_.depthNear>0&&(t=_.depthNear),_.depthFar>0&&(n=_.depthFar)),j.near=te.near=ee.near=t,j.far=te.far=ee.far=n,(re!==j.near||M!==j.far)&&(r.updateRenderState({depthNear:j.near,depthFar:j.far}),re=j.near,M=j.far),j.layers.mask=e.layers.mask|6,ee.layers.mask=j.layers.mask&-5,te.layers.mask=j.layers.mask&-3;let i=e.parent,a=j.cameras;se(j,i);for(let e=0;e<a.length;e++)se(a[e],i);j.projectionMatrix.copy(ee.projectionMatrix),j.projectionMatrixInverse.copy(ee.projectionMatrixInverse),A===null&&e.isPerspectiveCamera&&(A={camera:e,fov:e.fov,zoom:e.zoom}),ce(e,j,i)};function ce(e,t,n){n===null?e.matrix.copy(t.matrixWorld):(e.matrix.copy(n.matrixWorld),e.matrix.invert(),e.matrix.multiply(t.matrixWorld)),e.matrix.decompose(e.position,e.quaternion,e.scale),e.updateMatrixWorld(!0),e.projectionMatrix.copy(t.projectionMatrix),e.projectionMatrixInverse.copy(t.projectionMatrixInverse),e.isPerspectiveCamera&&(e.fov=lt*2*Math.atan(1/e.projectionMatrix.elements[5]),e.zoom=1)}this.getCamera=function(){return j},this.getFoveation=function(){if(f!==null||p!==null)return s},this.setFoveation=function(e){s=e,f!==null&&(f.fixedFoveation=e),p!==null&&p.fixedFoveation!==void 0&&(p.fixedFoveation=e)},this.hasDepthSensing=function(){return _.texture!==null},this.getDepthSensingMesh=function(){return _.getMesh(j)},this.getCameraTexture=function(e){return v[e]};let le=null;function ue(t,i){if(l=i.getViewerPose(c||a),m=i,l!==null){let t=l.views;p!==null&&(e.setRenderTargetFramebuffer(S,p.framebuffer),e.setRenderTarget(S));let i=!1;t.length!==j.cameras.length&&(j.cameras.length=0,i=!0);for(let n=0;n<t.length;n++){let r=t[n],a=null;if(p!==null)a=p.getViewport(r);else{let t=u.getViewSubImage(f,r);a=t.viewport,n===0&&(e.setRenderTargetTextures(S,t.colorTexture,t.depthStencilTexture),e.setRenderTarget(S))}let o=ne[n];o===void 0&&(o=new qa,o.layers.enable(n),o.viewport=new Zt,ne[n]=o),o.matrix.fromArray(r.transform.matrix),o.matrix.decompose(o.position,o.quaternion,o.scale),o.projectionMatrix.fromArray(r.projectionMatrix),o.projectionMatrixInverse.copy(o.projectionMatrix).invert(),o.viewport.set(a.x,a.y,a.width,a.height),n===0&&(j.matrix.copy(o.matrix),j.matrix.decompose(j.position,j.quaternion,j.scale)),i===!0&&j.cameras.push(o)}let a=r.enabledFeatures;if(a&&a.includes(`depth-sensing`)&&r.depthUsage==`gpu-optimized`&&h){u=n.getBinding();let e=u.getDepthInformation(t[0]);e&&e.isValid&&e.texture&&_.init(e,r.renderState)}if(a&&a.includes(`camera-access`)&&h){e.state.unbindTexture(),u=n.getBinding();for(let e=0;e<t.length;e++){let n=t[e].camera;if(n){let e=v[n];e||(e=new ra,v[n]=e);let t=u.getCameraImage(n);e.sourceTexture=t}}}}for(let e=0;e<C.length;e++){let t=w[e],n=C[e];t!==null&&n!==void 0&&n.update(t,i,c||a)}le&&le(t,i),i.detectedPlanes&&n.dispatchEvent({type:`planesdetected`,data:i}),m=null}let N=new So;N.setAnimationLoop(ue),this.setAnimationLoop=function(e){le=e},this.dispose=function(){}}},wl=new nn,Tl=new H;Tl.set(-1,0,0,0,1,0,0,0,1);function El(e,t){function n(e,t){e.matrixAutoUpdate===!0&&e.updateMatrix(),t.value.copy(e.matrix)}function r(t,n){n.color.getRGB(t.fogColor.value,fa(e)),n.isFog?(t.fogNear.value=n.near,t.fogFar.value=n.far):n.isFogExp2&&(t.fogDensity.value=n.density)}function i(e,t,n,r,i){t.isNodeMaterial?t.uniformsNeedUpdate=!1:t.isMeshBasicMaterial?a(e,t):t.isMeshLambertMaterial?(a(e,t),t.envMap&&(e.envMapIntensity.value=t.envMapIntensity)):t.isMeshToonMaterial?(a(e,t),d(e,t)):t.isMeshPhongMaterial?(a(e,t),u(e,t),t.envMap&&(e.envMapIntensity.value=t.envMapIntensity)):t.isMeshStandardMaterial?(a(e,t),f(e,t),t.isMeshPhysicalMaterial&&p(e,t,i)):t.isMeshMatcapMaterial?(a(e,t),m(e,t)):t.isMeshDepthMaterial?a(e,t):t.isMeshDistanceMaterial?(a(e,t),h(e,t)):t.isMeshNormalMaterial?a(e,t):t.isLineBasicMaterial?(o(e,t),t.isLineDashedMaterial&&s(e,t)):t.isPointsMaterial?c(e,t,n,r):t.isSpriteMaterial?l(e,t):t.isShadowMaterial?(e.color.value.copy(t.color),e.opacity.value=t.opacity):t.isShaderMaterial&&(t.uniformsNeedUpdate=!1)}function a(e,r){e.opacity.value=r.opacity,r.color&&e.diffuse.value.copy(r.color),r.emissive&&e.emissive.value.copy(r.emissive).multiplyScalar(r.emissiveIntensity),r.map&&(e.map.value=r.map,n(r.map,e.mapTransform)),r.alphaMap&&(e.alphaMap.value=r.alphaMap,n(r.alphaMap,e.alphaMapTransform)),r.bumpMap&&(e.bumpMap.value=r.bumpMap,n(r.bumpMap,e.bumpMapTransform),e.bumpScale.value=r.bumpScale,r.side===1&&(e.bumpScale.value*=-1)),r.normalMap&&(e.normalMap.value=r.normalMap,n(r.normalMap,e.normalMapTransform),e.normalScale.value.copy(r.normalScale),r.side===1&&e.normalScale.value.negate()),r.displacementMap&&(e.displacementMap.value=r.displacementMap,n(r.displacementMap,e.displacementMapTransform),e.displacementScale.value=r.displacementScale,e.displacementBias.value=r.displacementBias),r.emissiveMap&&(e.emissiveMap.value=r.emissiveMap,n(r.emissiveMap,e.emissiveMapTransform)),r.specularMap&&(e.specularMap.value=r.specularMap,n(r.specularMap,e.specularMapTransform)),r.alphaTest>0&&(e.alphaTest.value=r.alphaTest);let i=t.get(r),a=i.envMap,o=i.envMapRotation;a&&(e.envMap.value=a,e.envMapRotation.value.setFromMatrix4(wl.makeRotationFromEuler(o)).transpose(),a.isCubeTexture&&a.isRenderTargetTexture===!1&&e.envMapRotation.value.premultiply(Tl),e.reflectivity.value=r.reflectivity,e.ior.value=r.ior,e.refractionRatio.value=r.refractionRatio),r.lightMap&&(e.lightMap.value=r.lightMap,e.lightMapIntensity.value=r.lightMapIntensity,n(r.lightMap,e.lightMapTransform)),r.aoMap&&(e.aoMap.value=r.aoMap,e.aoMapIntensity.value=r.aoMapIntensity,n(r.aoMap,e.aoMapTransform))}function o(e,t){e.diffuse.value.copy(t.color),e.opacity.value=t.opacity,t.map&&(e.map.value=t.map,n(t.map,e.mapTransform))}function s(e,t){e.dashSize.value=t.dashSize,e.totalSize.value=t.dashSize+t.gapSize,e.scale.value=t.scale}function c(e,t,r,i){e.diffuse.value.copy(t.color),e.opacity.value=t.opacity,e.size.value=t.size*r,e.scale.value=i*.5,t.map&&(e.map.value=t.map,n(t.map,e.uvTransform)),t.alphaMap&&(e.alphaMap.value=t.alphaMap,n(t.alphaMap,e.alphaMapTransform)),t.alphaTest>0&&(e.alphaTest.value=t.alphaTest)}function l(e,t){e.diffuse.value.copy(t.color),e.opacity.value=t.opacity,e.rotation.value=t.rotation,t.map&&(e.map.value=t.map,n(t.map,e.mapTransform)),t.alphaMap&&(e.alphaMap.value=t.alphaMap,n(t.alphaMap,e.alphaMapTransform)),t.alphaTest>0&&(e.alphaTest.value=t.alphaTest)}function u(e,t){e.specular.value.copy(t.specular),e.shininess.value=Math.max(t.shininess,1e-4)}function d(e,t){t.gradientMap&&(e.gradientMap.value=t.gradientMap)}function f(e,t){e.metalness.value=t.metalness,t.metalnessMap&&(e.metalnessMap.value=t.metalnessMap,n(t.metalnessMap,e.metalnessMapTransform)),e.roughness.value=t.roughness,t.roughnessMap&&(e.roughnessMap.value=t.roughnessMap,n(t.roughnessMap,e.roughnessMapTransform)),t.envMap&&(e.envMapIntensity.value=t.envMapIntensity)}function p(e,t,r){e.ior.value=t.ior,t.diffuseRoughness>0&&(e.diffuseRoughness.value=t.diffuseRoughness,t.diffuseRoughnessMap&&(e.diffuseRoughnessMap.value=t.diffuseRoughnessMap,n(t.diffuseRoughnessMap,e.diffuseRoughnessMapTransform))),t.sheen>0&&(e.sheenColor.value.copy(t.sheenColor).multiplyScalar(t.sheen),e.sheenRoughness.value=t.sheenRoughness,t.sheenColorMap&&(e.sheenColorMap.value=t.sheenColorMap,n(t.sheenColorMap,e.sheenColorMapTransform)),t.sheenRoughnessMap&&(e.sheenRoughnessMap.value=t.sheenRoughnessMap,n(t.sheenRoughnessMap,e.sheenRoughnessMapTransform))),t.clearcoat>0&&(e.clearcoat.value=t.clearcoat,e.clearcoatRoughness.value=t.clearcoatRoughness,t.clearcoatMap&&(e.clearcoatMap.value=t.clearcoatMap,n(t.clearcoatMap,e.clearcoatMapTransform)),t.clearcoatRoughnessMap&&(e.clearcoatRoughnessMap.value=t.clearcoatRoughnessMap,n(t.clearcoatRoughnessMap,e.clearcoatRoughnessMapTransform)),t.clearcoatNormalMap&&(e.clearcoatNormalMap.value=t.clearcoatNormalMap,n(t.clearcoatNormalMap,e.clearcoatNormalMapTransform),e.clearcoatNormalScale.value.copy(t.clearcoatNormalScale),t.side===1&&e.clearcoatNormalScale.value.negate())),t.dispersion>0&&(e.dispersion.value=t.dispersion),t.retroreflectivity>0&&(e.retroreflectivity.value=t.retroreflectivity),t.iridescence>0&&(e.iridescence.value=t.iridescence,e.iridescenceIOR.value=t.iridescenceIOR,e.iridescenceThicknessMinimum.value=t.iridescenceThicknessMinimum,e.iridescenceThicknessMaximum.value=t.iridescenceThicknessMaximum,t.iridescenceMap&&(e.iridescenceMap.value=t.iridescenceMap,n(t.iridescenceMap,e.iridescenceMapTransform)),t.iridescenceThicknessMap&&(e.iridescenceThicknessMap.value=t.iridescenceThicknessMap,n(t.iridescenceThicknessMap,e.iridescenceThicknessMapTransform))),t.transmission>0&&(e.transmission.value=t.transmission,e.transmissionSamplerMap.value=r.texture,e.transmissionSamplerSize.value.set(r.width,r.height),t.transmissionMap&&(e.transmissionMap.value=t.transmissionMap,n(t.transmissionMap,e.transmissionMapTransform)),e.thickness.value=t.thickness,t.thicknessMap&&(e.thicknessMap.value=t.thicknessMap,n(t.thicknessMap,e.thicknessMapTransform)),e.attenuationDistance.value=t.attenuationDistance,e.attenuationColor.value.copy(t.attenuationColor)),t.anisotropy>0&&(e.anisotropyVector.value.set(t.anisotropy*Math.cos(t.anisotropyRotation),t.anisotropy*Math.sin(t.anisotropyRotation)),t.anisotropyMap&&(e.anisotropyMap.value=t.anisotropyMap,n(t.anisotropyMap,e.anisotropyMapTransform))),e.specularIntensity.value=t.specularIntensity,e.specularColor.value.copy(t.specularColor),t.specularColorMap&&(e.specularColorMap.value=t.specularColorMap,n(t.specularColorMap,e.specularColorMapTransform)),t.specularIntensityMap&&(e.specularIntensityMap.value=t.specularIntensityMap,n(t.specularIntensityMap,e.specularIntensityMapTransform))}function m(e,t){t.matcap&&(e.matcap.value=t.matcap)}function h(e,n){let r=t.get(n).light;e.referencePosition.value.setFromMatrixPosition(r.matrixWorld),e.nearDistance.value=r.shadow.camera.near,e.farDistance.value=r.shadow.camera.far}return{refreshFogUniforms:r,refreshMaterialUniforms:i}}function Dl(e,t,n,r){let i={},a={};function o(e,t){let n=t.program;r.uniformBlockBinding(e,n,i[e.id])}function s(e,n){let o=i[e.id];o===void 0&&(m(e),o=c(e),i[e.id]=o,e.addEventListener(`dispose`,g));let s=n.program;r.updateUBOMapping(e,s);let u=t.render.frame;a[e.id]!==u&&(l(e),a[e.id]=u)}function c(t){let n=e.createBuffer(),r=t.__size,i=t.usage;return e.bindBuffer(e.UNIFORM_BUFFER,n),e.bufferData(e.UNIFORM_BUFFER,r,i),e.bindBuffer(e.UNIFORM_BUFFER,null),n}function l(t){let n=i[t.id],r=t.uniforms,a=t.__cache;e.bindBuffer(e.UNIFORM_BUFFER,n);for(let e=0,t=r.length;e<t;e++){let t=r[e];if(Array.isArray(t))for(let n=0,r=t.length;n<r;n++)u(t[n],e,n,a);else u(t,e,0,a)}e.bindBuffer(e.UNIFORM_BUFFER,null)}function u(t,n,r,i){if(f(t,n,r,i)===!0){let n=t.__offset,r=t.value;if(Array.isArray(r)){let e=0;for(let n=0;n<r.length;n++){let i=r[n],a=h(i,!0);d(i,t.__data,e),e+=a.storage/Float32Array.BYTES_PER_ELEMENT}}else d(r,t.__data,0);e.bufferSubData(e.UNIFORM_BUFFER,n,t.__data)}}function d(e,t,n){typeof e==`number`||typeof e==`boolean`?t[n]=e:e.isMatrix3?(t[n]=e.elements[0],t[n+1]=e.elements[1],t[n+2]=e.elements[2],t[n+3]=0,t[n+4]=e.elements[3],t[n+5]=e.elements[4],t[n+6]=e.elements[5],t[n+7]=0,t[n+8]=e.elements[6],t[n+9]=e.elements[7],t[n+10]=e.elements[8],t[n+11]=0):ArrayBuffer.isView(e)?t.set(e.subarray(0,t.length-n),n):e.toArray(t,n)}function f(e,t,n,r){let i=e.value,a=t+`_`+n;if(Array.isArray(i)){r[a]===void 0&&(r[a]=[]);let e=r[a],t=!1;for(let n=0;n<i.length;n++)p(i[n],e,n)===!0&&(t=!0);return t}return p(i,r,a)}function p(e,t,n){if(t[n]===void 0)return t[n]=typeof e==`number`||typeof e==`boolean`?e:ArrayBuffer.isView(e)?e.slice():e.clone(),!0;{let r=t[n];if(typeof e==`number`||typeof e==`boolean`){if(r!==e)return t[n]=e,!0}else if(ArrayBuffer.isView(e))return!0;else if(r.equals(e)===!1)return r.copy(e),!0}return!1}function m(e){let t=e.uniforms,n=0;for(let e=0,r=t.length;e<r;e++){let r=Array.isArray(t[e])?t[e]:[t[e]];for(let i=0,a=r.length;i<a;i++){let a=r[i],o=Array.isArray(a.value)?a.value:[a.value],s=Array.isArray(t[e])||Array.isArray(a.value),c=n;for(let e=0,t=o.length;e<t;e++){let t=h(o[e],s),r=n%16,i=r%t.boundary,a=r+i;n+=i,a!==0&&16-a<t.storage&&(n+=16-a),e===0&&(c=n),n+=t.storage}a.__data=new(a.type===`int`?Int32Array:a.type===`uint`?Uint32Array:Float32Array)((n-c)/Float32Array.BYTES_PER_ELEMENT),a.__offset=c}}let r=n%16;return r>0&&(n+=16-r),e.__size=n,e.__cache={},this}function h(e,t){let n={boundary:0,storage:0};return typeof e==`number`||typeof e==`boolean`?(n.boundary=4,n.storage=4):e.isVector2?(n.boundary=8,n.storage=8):e.isVector3||e.isColor?(n.boundary=16,n.storage=12):e.isVector4?(n.boundary=16,n.storage=16):e.isMatrix3?(n.boundary=16,n.storage=48):e.isMatrix4?(n.boundary=16,n.storage=64):e.isTexture?L(`WebGLRenderer: Texture samplers can not be part of an uniforms group.`):ArrayBuffer.isView(e)?(n.boundary=16,n.storage=e.byteLength):L(`WebGLRenderer: Unsupported uniform value type.`,e),t===!0&&(n.boundary=16,n.storage=Math.ceil(n.storage/16)*16),n}function g(t){let n=t.target;n.removeEventListener(`dispose`,g),e.deleteBuffer(i[n.id]),delete i[n.id],delete a[n.id]}function _(){for(let t in i)e.deleteBuffer(i[t]);i={},a={}}return{bind:o,update:s,dispose:_}}var Ol=new Uint16Array([12469,15057,12620,14925,13266,14620,13807,14376,14323,13990,14545,13625,14713,13328,14840,12882,14931,12528,14996,12233,15039,11829,15066,11525,15080,11295,15085,10976,15082,10705,15073,10495,13880,14564,13898,14542,13977,14430,14158,14124,14393,13732,14556,13410,14702,12996,14814,12596,14891,12291,14937,11834,14957,11489,14958,11194,14943,10803,14921,10506,14893,10278,14858,9960,14484,14039,14487,14025,14499,13941,14524,13740,14574,13468,14654,13106,14743,12678,14818,12344,14867,11893,14889,11509,14893,11180,14881,10751,14852,10428,14812,10128,14765,9754,14712,9466,14764,13480,14764,13475,14766,13440,14766,13347,14769,13070,14786,12713,14816,12387,14844,11957,14860,11549,14868,11215,14855,10751,14825,10403,14782,10044,14729,9651,14666,9352,14599,9029,14967,12835,14966,12831,14963,12804,14954,12723,14936,12564,14917,12347,14900,11958,14886,11569,14878,11247,14859,10765,14828,10401,14784,10011,14727,9600,14660,9289,14586,8893,14508,8533,15111,12234,15110,12234,15104,12216,15092,12156,15067,12010,15028,11776,14981,11500,14942,11205,14902,10752,14861,10393,14812,9991,14752,9570,14682,9252,14603,8808,14519,8445,14431,8145,15209,11449,15208,11451,15202,11451,15190,11438,15163,11384,15117,11274,15055,10979,14994,10648,14932,10343,14871,9936,14803,9532,14729,9218,14645,8742,14556,8381,14461,8020,14365,7603,15273,10603,15272,10607,15267,10619,15256,10631,15231,10614,15182,10535,15118,10389,15042,10167,14963,9787,14883,9447,14800,9115,14710,8665,14615,8318,14514,7911,14411,7507,14279,7198,15314,9675,15313,9683,15309,9712,15298,9759,15277,9797,15229,9773,15166,9668,15084,9487,14995,9274,14898,8910,14800,8539,14697,8234,14590,7790,14479,7409,14367,7067,14178,6621,15337,8619,15337,8631,15333,8677,15325,8769,15305,8871,15264,8940,15202,8909,15119,8775,15022,8565,14916,8328,14804,8009,14688,7614,14569,7287,14448,6888,14321,6483,14088,6171,15350,7402,15350,7419,15347,7480,15340,7613,15322,7804,15287,7973,15229,8057,15148,8012,15046,7846,14933,7611,14810,7357,14682,7069,14552,6656,14421,6316,14251,5948,14007,5528,15356,5942,15356,5977,15353,6119,15348,6294,15332,6551,15302,6824,15249,7044,15171,7122,15070,7050,14949,6861,14818,6611,14679,6349,14538,6067,14398,5651,14189,5311,13935,4958,15359,4123,15359,4153,15356,4296,15353,4646,15338,5160,15311,5508,15263,5829,15188,6042,15088,6094,14966,6001,14826,5796,14678,5543,14527,5287,14377,4985,14133,4586,13869,4257,15360,1563,15360,1642,15358,2076,15354,2636,15341,3350,15317,4019,15273,4429,15203,4732,15105,4911,14981,4932,14836,4818,14679,4621,14517,4386,14359,4156,14083,3795,13808,3437,15360,122,15360,137,15358,285,15355,636,15344,1274,15322,2177,15281,2765,15215,3223,15120,3451,14995,3569,14846,3567,14681,3466,14511,3305,14344,3121,14037,2800,13753,2467,15360,0,15360,1,15359,21,15355,89,15346,253,15325,479,15287,796,15225,1148,15133,1492,15008,1749,14856,1882,14685,1886,14506,1783,14324,1608,13996,1398,13702,1183]),kl=null;function Al(){return kl===null&&(kl=new Ei(Ol,16,16,ee,v),kl.name=`DFG_LUT`,kl.minFilter=c,kl.magFilter=c,kl.wrapS=r,kl.wrapT=r,kl.generateMipmaps=!1,kl.needsUpdate=!0),kl}var jl=class{constructor(e={}){let{canvas:t=Qe(),context:n=null,depth:r=!0,stencil:i=!1,alpha:a=!1,antialias:o=!1,premultipliedAlpha:s=!0,preserveDrawingBuffer:c=!1,powerPreference:l=`default`,failIfMajorPerformanceCaveat:f=!1,reversedDepthBuffer:p=!1,outputBufferType:h=d}=e;this.isWebGLRenderer=!0;let _;if(n!==null){if(typeof WebGLRenderingContext<`u`&&n instanceof WebGLRenderingContext)throw Error(`THREE.WebGLRenderer: WebGL 1 is not supported since r163.`);_=n.getContextAttributes().alpha}else _=a;let S=h,C=new Set([ne,te,A]),w=new Set([d,g,m,x,y,b]),T=new Uint32Array(4),E=new Int32Array(4),D={textures:[],min:[],max:[],resolution:[]},O=null,k=null,ee=[],j=[],re=null;this.domElement=t,this.debug={checkShaderErrors:!0,diagnostics:{keywords:!1},onShaderError:null},this.autoClear=!0,this.autoClearColor=!0,this.autoClearDepth=!0,this.autoClearStencil=!0,this.sortObjects=!0,this.clippingPlanes=[],this.localClippingEnabled=!1,this.toneMapping=0,this.toneMappingExposure=1,this.transmissionResolutionScale=1;let M=this,ie=!1,ae=null,oe=null,se=null,ce=null;this._outputColorSpace=Ve;let le=0,ue=0,N=null,de=-1,fe=null,pe=new Zt,me=new Zt,he=null,ge=new U(0),_e=0,ve=t.width,ye=t.height,be=1,xe=null,Se=null,Ce=new Zt(0,0,ve,ye),we=new Zt(0,0,ve,ye),Te=!1,Ee=new Ai,De=new Mi,Oe=!1,ke=!1,Ae=new nn,je=new V,Me=new Zt,Ne={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0},Pe=!1;function Fe(){return N===null?be:1}let P=n;function Ie(e,n){return t.getContext(e,n)}let Le,Re,F,ze,I,Be,He,Ue,We,Ge,Ke,qe,Ye,Xe,Ze,$e,tt,nt,it,at,ot,st,ct;try{let e={alpha:!0,depth:r,stencil:i,antialias:o,premultipliedAlpha:s,preserveDrawingBuffer:c,powerPreference:l,failIfMajorPerformanceCaveat:f};if(`setAttribute`in t&&t.setAttribute(`data-engine`,`three.js r187`),t.addEventListener(`webglcontextlost`,z,!1),t.addEventListener(`webglcontextrestored`,dt,!1),t.addEventListener(`webglcontextcreationerror`,ft,!1),P===null){let t=`webgl2`;if(P=Ie(t,e),P===null)throw Ie(t)?Error(`THREE.WebGLRenderer: Error creating WebGL context with your selected attributes.`):Error(`THREE.WebGLRenderer: Error creating WebGL context.`)}lt()}catch(e){throw t.removeEventListener(`webglcontextlost`,z,!1),t.removeEventListener(`webglcontextrestored`,dt,!1),t.removeEventListener(`webglcontextcreationerror`,ft,!1),R(`WebGLRenderer: `+e.message),e}function lt(){Le=new Zo(P),Le.init(),ot=new yl(P,Le),Re=new jo(P,Le,e,ot),F=new _l(P,Le),Re.reversedDepthBuffer&&p&&F.buffers.depth.setReversed(!0),oe=P.createFramebuffer(),se=P.createFramebuffer(),ce=P.createFramebuffer(),ze=new es(P),I=new Zc,Be=new vl(P,Le,F,I,Re,ot,ze),He=new Xo(M),Ue=new Co(P),st=new ko(P,Ue),We=new Qo(P,Ue,ze,st),Ge=new ns(P,We,Ue,st,ze),nt=new ts(P,Re,Be),Ze=new Mo(I),Ke=new Xc(M,He,Le,Re,st,Ze),qe=new El(M,I),Ye=new tl,Xe=new cl(Le),tt=new Oo(M,He,F,Ge,_,s),$e=new gl(M,Ge,Re),ct=new Dl(P,ze,Re,F),it=new Ao(P,Le,ze),at=new $o(P,Le,ze),ze.programs=Ke.programs,M.capabilities=Re,M.extensions=Le,M.properties=I,M.renderLists=Ye,M.shadowMap=$e,M.state=F,M.info=ze}S!==1009&&(re=new is(S,t.width,t.height,o,r,i));let ut=new Cl(M,P);this.xr=ut,this.getContext=function(){return P},this.getContextAttributes=function(){return P.getContextAttributes()},this.forceContextLoss=function(){let e=Le.get(`WEBGL_lose_context`);e&&e.loseContext()},this.forceContextRestore=function(){let e=Le.get(`WEBGL_lose_context`);e&&e.restoreContext()},this.getPixelRatio=function(){return be},this.setPixelRatio=function(e){e!==void 0&&(be=e,this.setSize(ve,ye,!1))},this.getSize=function(e){return e.set(ve,ye)},this.setSize=function(e,n,r=!0){ut.isPresenting?L(`WebGLRenderer: Can't change size while VR device is presenting.`):(ve=e,ye=n,t.width=Math.floor(e*be),t.height=Math.floor(n*be),r===!0&&(t.style.width=e+`px`,t.style.height=n+`px`),re!==null&&re.setSize(t.width,t.height),this.setViewport(0,0,e,n))},this.getDrawingBufferSize=function(e){return e.set(ve*be,ye*be).floor()},this.setDrawingBufferSize=function(e,n,r){ve=e,ye=n,be=r,t.width=Math.floor(e*r),t.height=Math.floor(n*r),this.setViewport(0,0,e,n)},this.setEffects=function(e){if(S===1009)R(`WebGLRenderer: setEffects() requires outputBufferType set to HalfFloatType or FloatType.`);else{if(e){for(let t=0;t<e.length;t++)if(e[t].isOutputPass===!0){L(`WebGLRenderer: OutputPass is not needed in setEffects(). Tone mapping and color space conversion are applied automatically.`);break}}re.setEffects(e||[])}},this.getCurrentViewport=function(e){return e.copy(pe)},this.getViewport=function(e){return e.copy(Ce)},this.setViewport=function(e,t,n,r){e.isVector4?Ce.set(e.x,e.y,e.z,e.w):Ce.set(e,t,n,r),F.viewport(pe.copy(Ce).multiplyScalar(Fe()).round())},this.getScissor=function(e){return e.copy(we)},this.setScissor=function(e,t,n,r){e.isVector4?we.set(e.x,e.y,e.z,e.w):we.set(e,t,n,r),F.scissor(me.copy(we).multiplyScalar(Fe()).round())},this.getScissorTest=function(){return Te},this.setScissorTest=function(e){F.setScissorTest(Te=e)},this.setOpaqueSort=function(e){xe=e},this.setTransparentSort=function(e){Se=e},this.getClearColor=function(e){return e.copy(tt.getClearColor())},this.setClearColor=function(){tt.setClearColor(...arguments)},this.getClearAlpha=function(){return tt.getClearAlpha()},this.setClearAlpha=function(){tt.setClearAlpha(...arguments)},this.clear=function(e=!0,t=!0,n=!0){let r=0;if(e){let e=!1;if(N!==null){let t=N.texture.format;e=C.has(t)}if(e){let e=N.texture.type,t=w.has(e),n=tt.getClearColor(),r=tt.getClearAlpha(),i=n.r,a=n.g,o=n.b;t?(T[0]=i,T[1]=a,T[2]=o,T[3]=r,P.clearBufferuiv(P.COLOR,0,T)):(E[0]=i,E[1]=a,E[2]=o,E[3]=r,P.clearBufferiv(P.COLOR,0,E))}else r|=P.COLOR_BUFFER_BIT}t&&(r|=P.DEPTH_BUFFER_BIT,this.state.buffers.depth.setMask(!0)),n&&(r|=P.STENCIL_BUFFER_BIT,this.state.buffers.stencil.setMask(0xffffffff)),r!==0&&P.clear(r)},this.clearColor=function(){this.clear(!0,!1,!1)},this.clearDepth=function(){this.clear(!1,!0,!1)},this.clearStencil=function(){this.clear(!1,!1,!0)},this.setNodesHandler=function(e){e.setRenderer(this),ae=e},this.dispose=function(){t.removeEventListener(`webglcontextlost`,z,!1),t.removeEventListener(`webglcontextrestored`,dt,!1),t.removeEventListener(`webglcontextcreationerror`,ft,!1),tt.dispose(),Ye.dispose(),Xe.dispose(),Be.dispose(),I.dispose(),He.dispose(),Ge.dispose(),We.dispose(),st.dispose(),ct.dispose(),Ke.dispose(),ut.dispose(),ut.removeEventListener(`sessionstart`,yt),ut.removeEventListener(`sessionend`,bt),xt.stop()};function z(e){e.preventDefault(),et(`WebGLRenderer: Context Lost.`),ie=!0}function dt(){et(`WebGLRenderer: Context Restored.`),ie=!1;let e=ze.autoReset,t=$e.enabled,n=$e.autoUpdate,r=$e.needsUpdate,i=$e.type;lt(),ze.autoReset=e,$e.enabled=t,$e.autoUpdate=n,$e.needsUpdate=r,$e.type=i}function ft(e){R(`WebGLRenderer: A WebGL context could not be created. Reason: `,e.statusMessage)}function pt(e){let t=e.target;t.removeEventListener(`dispose`,pt),mt(t)}function mt(e){ht(e),I.remove(e)}function ht(e){let t=I.get(e).programs;t!==void 0&&(t.forEach(function(e){Ke.releaseProgram(e)}),e.isShaderMaterial&&Ke.releaseShaderCache(e))}this.renderBufferDirect=function(e,t,n,r,i,a){t===null&&(t=Ne);let o=i.isMesh&&i.matrixWorld.determinantAffine()<0,s=Mt(e,t,n,r,i);F.setMaterial(r,o);let c=n.index,l=1;if(r.wireframe===!0){if(c=We.getWireframeAttribute(n),c===void 0)return;l=2}let u=n.drawRange,d=n.attributes.position,f=u.start*l,p=(u.start+u.count)*l;a!==null&&(f=Math.max(f,a.start*l),p=Math.min(p,(a.start+a.count)*l)),c===null?d!=null&&(f=Math.max(f,0),p=Math.min(p,d.count)):(f=Math.max(f,0),p=Math.min(p,c.count));let m=p-f;if(m<0||m===1/0)return;st.setup(i,r,s,n,c);let h,g=it;if(c!==null&&(h=Ue.get(c),g=at,g.setIndex(h)),i.isMesh)r.wireframe===!0?(F.setLineWidth(r.wireframeLinewidth*Fe()),g.setMode(P.LINES)):g.setMode(P.TRIANGLES);else if(i.isLine){let e=r.linewidth;e===void 0&&(e=1),F.setLineWidth(e*Fe()),i.isLineSegments?g.setMode(P.LINES):i.isLineLoop?g.setMode(P.LINE_LOOP):g.setMode(P.LINE_STRIP)}else i.isPoints?g.setMode(P.POINTS):i.isSprite&&g.setMode(P.TRIANGLES);if(i.isBatchedMesh){if(Le.get(`WEBGL_multi_draw`))g.renderMultiDraw(i._multiDrawStarts,i._multiDrawCounts,i._multiDrawCount);else{let e=i._multiDrawStarts,t=i._multiDrawCounts,n=i._multiDrawCount,a=c?Ue.get(c).bytesPerElement:1,o=I.get(r).currentProgram.getUniforms();for(let r=0;r<n;r++)o.setValue(P,`_gl_DrawID`,r),g.render(e[r]/a,t[r])}}else if(i.isInstancedMesh)g.renderInstances(f,m,i.count);else if(n.isInstancedBufferGeometry){let e=n._maxInstanceCount===void 0?1/0:n._maxInstanceCount,t=Math.min(n.instanceCount,e);g.renderInstances(f,m,t)}else g.render(f,m)};function gt(e,t,n,r){ae!==null&&e.isNodeMaterial&&ae.setObject(r,e),Oe===!0&&Ze.setState(e,n,!1),e.transparent===!0&&e.side===2&&e.forceSinglePass===!1?(e.side=1,e.needsUpdate=!0,Ot(e,t,r),e.side=0,e.needsUpdate=!0,Ot(e,t,r),e.side=2):Ot(e,t,r)}this.compile=function(e,t,n=null){n===null&&(n=e),ae!==null&&ae.renderStart(e,t,n),k=Xe.get(n),k.init(t),j.push(k),n.traverseVisible(function(e){e.isLight&&e.layers.test(t.layers)&&(k.pushLight(e),e.castShadow&&k.pushShadow(e))}),e!==n&&e.traverseVisible(function(e){e.isLight&&e.layers.test(t.layers)&&(k.pushLight(e),e.castShadow&&k.pushShadow(e))}),k.setupLights(),ae!==null&&ae.updateLights(k.state.lightsArray),ke=this.localClippingEnabled,Oe=Ze.init(this.clippingPlanes,ke),Oe===!0&&Ze.setGlobalState(this.clippingPlanes,t),ae!==null&&$e.render(k.state.shadowsArray,n,t);let r=new Set;return e.traverse(function(e){if(!(e.isMesh||e.isPoints||e.isLine||e.isSprite))return;let i=e.material;if(i){if(Array.isArray(i))for(let a=0;a<i.length;a++){let o=i[a];gt(o,n,t,e),r.add(o)}else gt(i,n,t,e),r.add(i)}}),k=j.pop(),ae!==null&&ae.renderEnd(),r},this.compileAsync=function(e,t,n=null){let r=this.compile(e,t,n);return new Promise(t=>{function n(){r.forEach(function(e){let t=I.get(e).currentProgram;(t===void 0||t.isReady())&&r.delete(e)}),r.size===0?t(e):setTimeout(n,10)}Le.get(`KHR_parallel_shader_compile`)===null?setTimeout(n,10):n()})};let _t=null;function vt(e){_t&&_t(e)}function yt(){xt.stop()}function bt(){xt.start()}let xt=new So;xt.setAnimationLoop(vt),typeof self<`u`&&xt.setContext(self),this.setAnimationLoop=function(e){_t=e,ut.setAnimationLoop(e),e===null?xt.stop():xt.start()},ut.addEventListener(`sessionstart`,yt),ut.addEventListener(`sessionend`,bt),this.render=function(e,t){if(t!==void 0&&t.isCamera!==!0){R(`WebGLRenderer.render: camera is not an instance of THREE.Camera.`);return}if(ie===!0)return;ae!==null&&ae.renderStart(e,t);let n=ut.enabled===!0&&ut.isPresenting===!0,r=re!==null&&(N===null||n)&&re.begin(M,N);if(e.matrixWorldAutoUpdate===!0&&e.updateMatrixWorld(),t.parent===null&&t.matrixWorldAutoUpdate===!0&&t.updateMatrixWorld(),ut.enabled===!0&&ut.isPresenting===!0&&(re===null||re.isCompositing()===!1)&&(ut.cameraAutoUpdate===!0&&ut.updateCamera(t),t=ut.getCamera()),e.isScene===!0&&e.onBeforeRender(M,e,t,N),k=Xe.get(e,j.length),k.init(t),k.state.textureUnits=Be.getTextureUnits(),j.push(k),Ae.multiplyMatrices(t.projectionMatrix,t.matrixWorldInverse),t.isArrayCamera?De.setFromArrayCamera(t):Ee.setFromProjectionMatrix(Ae,Je,t.reversedDepth),ke=this.localClippingEnabled,Oe=Ze.init(this.clippingPlanes,ke),O=Ye.get(e,ee.length),O.init(),ee.push(O),this.info.render.frame++,ut.enabled===!0&&ut.isPresenting===!0){let e=M.xr.getDepthSensingMesh();e!==null&&St(e,t,-1/0,M.sortObjects)}St(e,t,0,M.sortObjects),O.finish(),ae!==null&&ae.updateLights(k.state.lightsArray),M.sortObjects===!0&&O.sort(xe,Se),Pe=ut.enabled===!1||ut.isPresenting===!1||ut.hasDepthSensing()===!1,Pe&&tt.addToRenderList(O,e),this.info.autoReset===!0&&this.info.reset(),Oe===!0&&Ze.beginShadows();let i=k.state.shadowsArray;if($e.render(i,e,t),Oe===!0&&Ze.endShadows(),(r&&re.hasRenderPass())===!1){let n=O.opaque,r=O.transmissive;if(k.setupLights(),t.isArrayCamera){let i=t.cameras;if(r.length>0)for(let t=0,a=i.length;t<a;t++)wt(n,r,e,i[t]);Pe&&tt.render(e);for(let t=0,n=i.length;t<n;t++){let n=i[t];Ct(O,e,n,n.viewport)}}else r.length>0&&wt(n,r,e,t),Pe&&tt.render(e),Ct(O,e,t)}N!==null&&ue===0&&(Be.updateMultisampleRenderTarget(N),Be.updateRenderTargetMipmap(N)),r&&re.end(M),e.isScene===!0&&e.onAfterRender(M,e,t),st.resetDefaultState(),de=-1,fe=null,j.pop(),j.length>0?(k=j[j.length-1],Be.setTextureUnits(k.state.textureUnits),Oe===!0&&Ze.setGlobalState(M.clippingPlanes,k.state.camera)):k=null,ee.pop(),O=ee.length>0?ee[ee.length-1]:null,ae!==null&&ae.renderEnd()};function St(e,t,n,r){if(e.visible===!1)return;if(e.layers.test(t.layers)){if(e.isGroup)n=e.renderOrder;else if(e.isLOD)e.autoUpdate===!0&&e.update(t);else if(e.isLight)k.pushLight(e),e.castShadow&&k.pushShadow(e);else if(e.isSprite){let i=t.isArrayCamera?De:Ee;if(!e.frustumCulled||e.intersectsFrustum(i)){r&&Me.setFromMatrixPosition(e.matrixWorld).applyMatrix4(Ae);let i=Ge.update(e),a=e.material;a.visible&&O.push(e,i,a,n,Me.z,null,t)}}else if(e.isMesh||e.isLine||e.isPoints){let i=t.isArrayCamera?De:Ee;if(!e.frustumCulled||e.intersectsFrustum(i)){let i=Ge.update(e),a=e.material;if(r&&(e.boundingSphere===void 0?(i.boundingSphere===null&&i.computeBoundingSphere(),Me.copy(i.boundingSphere.center)):(e.boundingSphere===null&&e.computeBoundingSphere(),Me.copy(e.boundingSphere.center)),Me.applyMatrix4(e.matrixWorld).applyMatrix4(Ae)),Array.isArray(a)){let r=i.groups;for(let o=0,s=r.length;o<s;o++){let s=r[o],c=a[s.materialIndex];c&&c.visible&&O.push(e,i,c,n,Me.z,s,t)}}else a.visible&&O.push(e,i,a,n,Me.z,null,t)}}}let i=e.children;for(let e=0,a=i.length;e<a;e++)St(i[e],t,n,r)}function Ct(e,t,n,r){let{opaque:i,transmissive:a,transparent:o}=e;k.setupLightsView(n),Oe===!0&&Ze.setGlobalState(M.clippingPlanes,n),r&&F.viewport(pe.copy(r)),i.length>0&&Tt(i,t,n),a.length>0&&Tt(a,t,n),o.length>0&&Tt(o,t,n),F.buffers.depth.setTest(!0),F.buffers.depth.setMask(!0),F.buffers.color.setMask(!0),F.setPolygonOffset(!1)}function wt(e,t,n,r){if((n.isScene===!0?n.overrideMaterial:null)!==null)return;if(k.state.transmissionRenderTarget[r.id]===void 0){let e=Le.has(`EXT_color_buffer_half_float`)||Le.has(`EXT_color_buffer_float`);k.state.transmissionRenderTarget[r.id]=new $t(1,1,{generateMipmaps:!0,type:e?v:d,minFilter:u,samples:Math.max(4,Re.samples),stencilBuffer:i,resolveDepthBuffer:!1,resolveStencilBuffer:!1,storeMultisampledDepthBuffer:!1,storeMultisampledStencilBuffer:!1,colorSpace:Bt.workingColorSpace})}let a=k.state.transmissionRenderTarget[r.id],o=r.viewport||pe;a.setSize(o.z*M.transmissionResolutionScale,o.w*M.transmissionResolutionScale);let s=M.getRenderTarget(),c=M.getActiveCubeFace(),l=M.getActiveMipmapLevel();M.setRenderTarget(a),M.getClearColor(ge),_e=M.getClearAlpha(),_e<1&&M.setClearColor(0xffffff,.5),M.clear(),Pe&&tt.render(n);let f=M.toneMapping;M.toneMapping=0;let p=r.viewport;if(r.viewport!==void 0&&(r.viewport=void 0),k.setupLightsView(r),Oe===!0&&Ze.setGlobalState(M.clippingPlanes,r),Tt(e,n,r),Be.updateMultisampleRenderTarget(a),Be.updateRenderTargetMipmap(a),Le.has(`WEBGL_multisampled_render_to_texture`)===!1){let e=!1;for(let i=0,a=t.length;i<a;i++){let{object:a,geometry:o,material:s,group:c}=t[i];if(s.side===2&&a.layers.test(r.layers)){let t=s.side;s.side=1,s.needsUpdate=!0,Et(a,n,r,o,s,c),s.side=t,s.needsUpdate=!0,e=!0}}e===!0&&(Be.updateMultisampleRenderTarget(a),Be.updateRenderTargetMipmap(a))}M.setRenderTarget(s,c,l),M.setClearColor(ge,_e),p!==void 0&&(r.viewport=p),M.toneMapping=f}function Tt(e,t,n){let r=t.isScene===!0?t.overrideMaterial:null;for(let i=0,a=e.length;i<a;i++){let a=e[i],{object:o,geometry:s,group:c}=a,l=a.material;l.allowOverride===!0&&r!==null&&(l=r),o.layers.test(n.layers)&&Et(o,t,n,s,l,c)}}function Et(e,t,n,r,i,a){ae!==null&&i.isNodeMaterial&&ae.setObject(e,i),e.onBeforeRender(M,t,n,r,i,a),e.modelViewMatrix.multiplyMatrices(n.matrixWorldInverse,e.matrixWorld),e.normalMatrix.getNormalMatrix(e.modelViewMatrix),i.onBeforeRender(M,t,n,r,e,a),i.transparent===!0&&i.side===2&&i.forceSinglePass===!1?(i.side=1,i.needsUpdate=!0,M.renderBufferDirect(n,t,r,i,e,a),i.side=0,i.needsUpdate=!0,M.renderBufferDirect(n,t,r,i,e,a),i.side=2):M.renderBufferDirect(n,t,r,i,e,a),e.onAfterRender(M,t,n,r,i,a)}function Dt(e){let t=0;for(let n of e)n.texture!==null&&t++;return t}function Ot(e,t,n){t.isScene!==!0&&(t=Ne);let r=I.get(e),i=k.state.lights,a=k.state.shadowsArray,o=i.state.version,s=Ke.getParameters(e,i.state,a,t,n,k.state.lightProbeGridArray),c=Ke.getProgramCacheKey(s),l=r.programs;r.environment=e.isMeshStandardMaterial||e.isMeshLambertMaterial||e.isMeshPhongMaterial?t.environment:null,r.fog=t.fog;let u=e.isMeshStandardMaterial||e.isMeshLambertMaterial&&!e.envMap||e.isMeshPhongMaterial&&!e.envMap;r.envMap=He.get(e.envMap||r.environment,u),r.envMapRotation=r.environment!==null&&e.envMap===null?t.environmentRotation:e.envMapRotation,l===void 0&&(e.addEventListener(`dispose`,pt),l=new Map,r.programs=l,r.programVariants=new Map);let d=l.get(c);if(d!==void 0){if(r.currentProgram===d&&r.lightsStateVersion===o)return jt(e,s),d}else s.uniforms=Ke.getUniforms(e),ae!==null&&e.isNodeMaterial&&ae.build(e,n,s),e.onBeforeCompile(s,M),d=Ke.acquireProgram(s,c),l.set(c,d),r.uniforms=s.uniforms;let f=r.uniforms;return(!e.isShaderMaterial&&!e.isRawShaderMaterial||e.clipping===!0)&&(f.clippingPlanes=Ze.uniform),jt(e,s),r.needsLights=Nt(e),r.lightsStateVersion=o,r.needsLights&&(f.ambientLightColor.value=i.state.ambient,f.lightProbe.value=i.state.probe,f.sunLights.value=i.state.sun,f.sunLightShadows.value=i.state.sunShadow,f.directionalLights.value=i.state.directional,f.directionalLightShadows.value=i.state.directionalShadow,f.spotLights.value=i.state.spot,f.spotLightShadows.value=i.state.spotShadow,f.rectAreaLights.value=i.state.rectArea,f.ltc_1.value=i.state.rectAreaLTC1,f.ltc_2.value=i.state.rectAreaLTC2,f.pointLights.value=i.state.point,f.pointLightShadows.value=i.state.pointShadow,f.hemisphereLights.value=i.state.hemi,f.sunShadowMatrix.value=i.state.sunShadowMatrix,f.sunShadowCascade.value=i.state.sunShadowCascade,f.directionalShadowMatrix.value=i.state.directionalShadowMatrix,f.spotLightMatrix.value=i.state.spotLightMatrix,f.spotLightMap.value=i.state.spotLightMap,f.pointShadowMatrix.value=i.state.pointShadowMatrix),r.numLightProbeGrids=Dt(k.state.lightProbeGridArray),r.currentProgram=d,r.uniformsList=null,d}function kt(e,t,n,r,i){let a=I.get(e),o=a.currentProgram.id+`,`+r+`,`+i,s=a.programVariants.get(o);return s===void 0?(s=Ot(e,t,n),a.programVariants.set(o,s)):(a.currentProgram=s,a.uniformsList=null,a.outputColorSpace=r,a.toneMapping=i),s}function At(e){if(e.uniformsList===null){let t=e.currentProgram.getUniforms();e.uniformsList=pc.seqWithValue(t.seq,e.uniforms)}return e.uniformsList}function jt(e,t){let n=I.get(e);n.outputColorSpace=t.outputColorSpace,n.batching=t.batching,n.batchingColor=t.batchingColor,n.instancing=t.instancing,n.instancingColor=t.instancingColor,n.instancingMorph=t.instancingMorph,n.skinning=t.skinning,n.morphTargets=t.morphTargets,n.morphNormals=t.morphNormals,n.morphColors=t.morphColors,n.morphTargetsCount=t.morphTargetsCount,n.numClippingPlanes=t.numClippingPlanes,n.numIntersection=t.numClipIntersection,n.vertexAlphas=t.vertexAlphas,n.vertexTangents=t.vertexTangents,n.toneMapping=t.toneMapping}function Mt(e,t,n,r,i){t.isScene!==!0&&(t=Ne),Be.resetTextureUnits();let a=t.fog,o=r.isMeshStandardMaterial||r.isMeshLambertMaterial||r.isMeshPhongMaterial?t.environment:null,s=N===null?M.outputColorSpace:N.isXRRenderTarget===!0?N.texture.colorSpace:Bt.workingColorSpace,c=r.isMeshStandardMaterial||r.isMeshLambertMaterial&&!r.envMap||r.isMeshPhongMaterial&&!r.envMap,l=He.get(r.envMap||o,c),u=r.vertexColors===!0&&!!n.attributes.color&&n.attributes.color.itemSize===4,d=!!n.attributes.tangent&&(!!r.normalMap||r.anisotropy>0),f=!!n.morphAttributes.position,p=!!n.morphAttributes.normal,m=!!n.morphAttributes.color,h=0;r.toneMapped&&(N===null||N.isXRRenderTarget===!0)&&(h=M.toneMapping);let g=n.morphAttributes.position||n.morphAttributes.normal||n.morphAttributes.color,_=g===void 0?0:g.length,v=I.get(r),y=k.state.lights;if(Oe===!0&&(ke===!0||e!==fe)){let t=e===fe&&r.id===de;Ze.setState(r,e,t)}let b=!1,x=!1;r.version===v.__version?v.needsLights&&v.lightsStateVersion!==y.state.version||i.isBatchedMesh&&v.batching===!1||!i.isBatchedMesh&&v.batching===!0||i.isBatchedMesh&&v.batchingColor===!0&&i._colorsTexture===null||i.isBatchedMesh&&v.batchingColor===!1&&i._colorsTexture!==null||i.isInstancedMesh&&v.instancing===!1||!i.isInstancedMesh&&v.instancing===!0||i.isSkinnedMesh&&v.skinning===!1||!i.isSkinnedMesh&&v.skinning===!0||i.isInstancedMesh&&v.instancingColor===!0&&i.instanceColor===null||i.isInstancedMesh&&v.instancingColor===!1&&i.instanceColor!==null||i.isInstancedMesh&&v.instancingMorph===!0&&i.morphTexture===null||i.isInstancedMesh&&v.instancingMorph===!1&&i.morphTexture!==null?b=!0:v.envMap===l?r.fog===!0&&v.fog!==a||v.numClippingPlanes!==void 0&&(v.numClippingPlanes!==Ze.numPlanes||v.numIntersection!==Ze.numIntersection)?b=!0:v.vertexAlphas===u&&v.vertexTangents===d&&v.morphTargets===f&&v.morphNormals===p&&v.morphColors===m&&v.morphTargetsCount===_&&v.numLightProbeGrids===Dt(k.state.lightProbeGridArray)?(v.outputColorSpace!==s||v.toneMapping!==h)&&(x=!0):b=!0:b=!0:(b=!0,v.__version=r.version);let S=v.currentProgram;(b===!0||x===!0)&&(S=x===!0?kt(r,t,i,s,h):Ot(r,t,i),ae&&r.isNodeMaterial&&ae.onUpdateProgram(r,S,v));let C=!1,w=!1,T=!1,E=S.getUniforms(),O=v.uniforms;if(F.useProgram(S.program)&&(C=!0,w=!0,T=!0),r.id!==de&&(de=r.id,w=!0),C||fe!==e){F.buffers.depth.getReversed()&&e.reversedDepth!==!0&&(e._reversedDepth=!0,e.updateProjectionMatrix()),E.setValue(P,`projectionMatrix`,e.projectionMatrix),E.setValue(P,`viewMatrix`,e.matrixWorldInverse);let t=E.map.cameraPosition;t!==void 0&&t.setValue(P,je.setFromMatrixPosition(e.matrixWorld)),Re.logarithmicDepthBuffer&&E.setValue(P,`logDepthBufFC`,2/(Math.log(e.far+1)/Math.LN2)),(r.isMeshPhongMaterial||r.isMeshToonMaterial||r.isMeshLambertMaterial||r.isMeshBasicMaterial||r.isMeshStandardMaterial||r.isShaderMaterial)&&E.setValue(P,`isOrthographic`,e.isOrthographicCamera===!0),fe!==e&&(fe=e,w=!0,T=!0)}if(v.needsLights&&(y.state.sunShadowMap.length>0&&E.setValue(P,`sunShadowMap`,y.state.sunShadowMap,Be),y.state.directionalShadowMap.length>0&&E.setValue(P,`directionalShadowMap`,y.state.directionalShadowMap,Be),y.state.spotShadowMap.length>0&&E.setValue(P,`spotShadowMap`,y.state.spotShadowMap,Be),y.state.pointShadowMap.length>0&&E.setValue(P,`pointShadowMap`,y.state.pointShadowMap,Be)),i.isSkinnedMesh){E.setOptional(P,i,`bindMatrix`),E.setOptional(P,i,`bindMatrixInverse`);let e=i.skeleton;e&&(e.boneTexture===null&&e.computeBoneTexture(),E.setValue(P,`boneTexture`,e.boneTexture,Be))}i.isBatchedMesh&&(E.setOptional(P,i,`batchingTexture`),E.setValue(P,`batchingTexture`,i._matricesTexture,Be),E.setOptional(P,i,`batchingIdTexture`),E.setValue(P,`batchingIdTexture`,i._indirectTexture,Be),E.setOptional(P,i,`batchingColorTexture`),i._colorsTexture!==null&&E.setValue(P,`batchingColorTexture`,i._colorsTexture,Be));let A=n.morphAttributes;if((A.position!==void 0||A.normal!==void 0||A.color!==void 0)&&nt.update(i,n,S),(w||v.receiveShadow!==i.receiveShadow)&&(v.receiveShadow=i.receiveShadow,E.setValue(P,`receiveShadow`,i.receiveShadow)),(r.isMeshStandardMaterial||r.isMeshLambertMaterial||r.isMeshPhongMaterial)&&r.envMap===null&&t.environment!==null&&(O.envMapIntensity.value=t.environmentIntensity),O.dfgLUT!==void 0&&(O.dfgLUT.value=Al()),w){if(E.setValue(P,`toneMappingExposure`,M.toneMappingExposure),v.needsLights&&B(O,T),a&&r.fog===!0&&qe.refreshFogUniforms(O,a),qe.refreshMaterialUniforms(O,r,be,ye,k.state.transmissionRenderTarget[e.id]),v.needsLights&&v.numLightProbeGrids>0){let e=D,t=0;for(let n of k.state.lightProbeGridArray)n.texture!==null&&(e.textures[t]=n.texture,e.min[t]=n.boundingBox.min,e.max[t]=n.boundingBox.max,e.resolution[t]=n.resolution,t++);for(let n in e)e[n].length=t;O.probesSH.value=e.textures,O.probesMin.value=e.min,O.probesMax.value=e.max,O.probesResolution.value=e.resolution}pc.upload(P,At(v),O,Be)}if(r.isShaderMaterial&&r.uniformsNeedUpdate===!0&&(pc.upload(P,At(v),O,Be),r.uniformsNeedUpdate=!1),r.isSpriteMaterial&&E.setValue(P,`center`,i.center),E.setValue(P,`modelViewMatrix`,i.modelViewMatrix),E.setValue(P,`normalMatrix`,i.normalMatrix),E.setValue(P,`modelMatrix`,i.matrixWorld),r.uniformsGroups!==void 0){let e=r.uniformsGroups;for(let t=0,n=e.length;t<n;t++){let n=e[t];ct.update(n,S),ct.bind(n,S)}}return S}function B(e,t){e.ambientLightColor.needsUpdate=t,e.lightProbe.needsUpdate=t,e.sunLights.needsUpdate=t,e.sunLightShadows.needsUpdate=t,e.directionalLights.needsUpdate=t,e.directionalLightShadows.needsUpdate=t,e.pointLights.needsUpdate=t,e.pointLightShadows.needsUpdate=t,e.spotLights.needsUpdate=t,e.spotLightShadows.needsUpdate=t,e.rectAreaLights.needsUpdate=t,e.hemisphereLights.needsUpdate=t}function Nt(e){return e.isMeshLambertMaterial||e.isMeshToonMaterial||e.isMeshPhongMaterial||e.isMeshStandardMaterial||e.isShadowMaterial||e.isShaderMaterial&&e.lights===!0}this.getActiveCubeFace=function(){return le},this.getActiveMipmapLevel=function(){return ue},this.getRenderTarget=function(){return N},this.setRenderTargetTextures=function(e,t,n){let r=I.get(e);r.__autoAllocateDepthBuffer=e.resolveDepthBuffer===!1,r.__autoAllocateDepthBuffer===!1&&(r.__useRenderToTexture=!1),I.get(e.texture).__webglTexture=t,I.get(e.depthTexture).__webglTexture=r.__autoAllocateDepthBuffer?void 0:n,r.__hasExternalTextures=!0},this.setRenderTargetFramebuffer=function(e,t){let n=I.get(e);n.__webglFramebuffer=t,n.__useDefaultFramebuffer=t===void 0},this.setRenderTarget=function(e,t=0,n=0){N=e,le=t,ue=n;let r=null,i=!1,a=!1;if(e){let o=I.get(e);if(o.__useDefaultFramebuffer!==void 0){F.bindFramebuffer(P.FRAMEBUFFER,o.__webglFramebuffer),pe.copy(e.viewport),me.copy(e.scissor),he=e.scissorTest,F.viewport(pe),F.scissor(me),F.setScissorTest(he),de=-1;return}if(o.__webglFramebuffer===void 0)Be.setupRenderTarget(e);else if(o.__hasExternalTextures)Be.rebindTextures(e,I.get(e.texture).__webglTexture,I.get(e.depthTexture).__webglTexture);else if(e.depthBuffer){let t=e.depthTexture;if(o.__boundDepthTexture!==t){if(t!==null&&I.has(t)&&(e.width!==t.image.width||e.height!==t.image.height))throw Error(`THREE.WebGLRenderer: Attached DepthTexture is initialized to the incorrect size.`);Be.setupDepthRenderbuffer(e)}}let s=e.texture;(s.isData3DTexture||s.isDataArrayTexture||s.isCompressedArrayTexture)&&(a=!0);let c=I.get(e).__webglFramebuffer;e.isWebGLCubeRenderTarget?(r=Array.isArray(c[t])?c[t][n]:c[t],i=!0):r=e.samples>0&&Be.useMultisampledRTT(e)===!1?I.get(e).__webglMultisampledFramebuffer:Array.isArray(c)?c[n]:c,pe.copy(e.viewport),me.copy(e.scissor),he=e.scissorTest}else pe.copy(Ce).multiplyScalar(be).floor(),me.copy(we).multiplyScalar(be).floor(),he=Te;if(n!==0&&(r=oe),F.bindFramebuffer(P.FRAMEBUFFER,r)&&F.drawBuffers(e,r),F.viewport(pe),F.scissor(me),F.setScissorTest(he),i){let r=I.get(e.texture);P.framebufferTexture2D(P.FRAMEBUFFER,P.COLOR_ATTACHMENT0,P.TEXTURE_CUBE_MAP_POSITIVE_X+t,r.__webglTexture,n)}else if(a){let r=t;for(let t=0;t<e.textures.length;t++){let i=I.get(e.textures[t]);P.framebufferTextureLayer(P.FRAMEBUFFER,P.COLOR_ATTACHMENT0+t,i.__webglTexture,n,r)}}else if(e!==null&&n!==0){let t=I.get(e.texture);P.framebufferTexture2D(P.FRAMEBUFFER,P.COLOR_ATTACHMENT0,P.TEXTURE_2D,t.__webglTexture,n)}de=-1};function Pt(e){let t=I.get(e);return(t.__readFormat!==e.format||t.__readType!==e.type)&&(t.__readFormat=e.format,t.__readType=e.type,t.__formatReadable=Re.textureFormatReadable(e.format),t.__typeReadable=Re.textureTypeReadable(e.type)),t}this.readRenderTargetPixels=function(e,t,n,r,i,a,o,s=0){if(!(e&&e.isWebGLRenderTarget)){R(`WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.`);return}let c=I.get(e).__webglFramebuffer;if(e.isWebGLCubeRenderTarget&&o!==void 0&&(c=c[o],Array.isArray(c)&&(c=c[0])),c){F.bindFramebuffer(P.FRAMEBUFFER,c);try{let o=e.textures[s],c=o.format,l=o.type;e.textures.length>1&&P.readBuffer(P.COLOR_ATTACHMENT0+s);let u=Pt(o);if(u.__formatReadable===!1){R(`WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.`);return}if(u.__typeReadable===!1){R(`WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.`);return}t>=0&&t<=e.width-r&&n>=0&&n<=e.height-i&&P.readPixels(t,n,r,i,ot.convert(c),ot.convert(l),a)}finally{let e=N===null?null:I.get(N).__webglFramebuffer;F.bindFramebuffer(P.FRAMEBUFFER,e)}}},this.readRenderTargetPixelsAsync=async function(e,t,n,r,i,a,o,s=0){if(!(e&&e.isWebGLRenderTarget))throw Error(`THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.`);let c=I.get(e).__webglFramebuffer;if(e.isWebGLCubeRenderTarget&&o!==void 0&&(c=c[o],Array.isArray(c)&&(c=c[0])),c){if(t>=0&&t<=e.width-r&&n>=0&&n<=e.height-i){F.bindFramebuffer(P.FRAMEBUFFER,c);let o=e.textures[s],l=o.format,u=o.type;e.textures.length>1&&P.readBuffer(P.COLOR_ATTACHMENT0+s);let d=Pt(o);if(d.__formatReadable===!1)throw Error(`THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.`);if(d.__typeReadable===!1)throw Error(`THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.`);let f=P.createBuffer();P.bindBuffer(P.PIXEL_PACK_BUFFER,f),P.bufferData(P.PIXEL_PACK_BUFFER,a.byteLength,P.STREAM_READ),P.readPixels(t,n,r,i,ot.convert(l),ot.convert(u),0),P.bindBuffer(P.PIXEL_PACK_BUFFER,null);let p=N===null?null:I.get(N).__webglFramebuffer;F.bindFramebuffer(P.FRAMEBUFFER,p);let m=P.fenceSync(P.SYNC_GPU_COMMANDS_COMPLETE,0);return P.flush(),await rt(P,m,4),P.bindBuffer(P.PIXEL_PACK_BUFFER,f),P.getBufferSubData(P.PIXEL_PACK_BUFFER,0,a),P.bindBuffer(P.PIXEL_PACK_BUFFER,null),P.deleteBuffer(f),P.deleteSync(m),a}throw Error(`THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.`)}},this.copyFramebufferToTexture=function(e,t=null,n=0){let r=2**-n,i=Math.floor(e.image.width*r),a=Math.floor(e.image.height*r),o=t===null?0:t.x,s=t===null?0:t.y;Be.setTexture2D(e,0),P.copyTexSubImage2D(P.TEXTURE_2D,n,0,0,o,s,i,a),F.unbindTexture()},this.copyTextureToTexture=function(e,t,n=null,r=null,i=0,a=0){let o,s,c,l,u,d,f,p,m,h=e.isCompressedTexture?e.mipmaps[a]:e.image;if(n!==null)o=n.max.x-n.min.x,s=n.max.y-n.min.y,c=n.isBox3?n.max.z-n.min.z:1,l=n.min.x,u=n.min.y,d=n.isBox3?n.min.z:0;else{let t=2**-i;o=Math.floor(h.width*t),s=Math.floor(h.height*t),c=e.isDataArrayTexture?h.depth:e.isData3DTexture?Math.floor(h.depth*t):1,l=0,u=0,d=0}r===null?(f=0,p=0,m=0):(f=r.x,p=r.y,m=r.z);let g=ot.convert(t.format),_=ot.convert(t.type),v;t.isData3DTexture?(Be.setTexture3D(t,0),v=P.TEXTURE_3D):t.isDataArrayTexture||t.isCompressedArrayTexture?(Be.setTexture2DArray(t,0),v=P.TEXTURE_2D_ARRAY):(Be.setTexture2D(t,0),v=P.TEXTURE_2D),F.activeTexture(P.TEXTURE0),F.pixelStorei(P.UNPACK_FLIP_Y_WEBGL,t.flipY),F.pixelStorei(P.UNPACK_PREMULTIPLY_ALPHA_WEBGL,t.premultiplyAlpha),F.pixelStorei(P.UNPACK_ALIGNMENT,t.unpackAlignment);let y=F.getParameter(P.UNPACK_ROW_LENGTH),b=F.getParameter(P.UNPACK_IMAGE_HEIGHT),x=F.getParameter(P.UNPACK_SKIP_PIXELS),S=F.getParameter(P.UNPACK_SKIP_ROWS),C=F.getParameter(P.UNPACK_SKIP_IMAGES);F.pixelStorei(P.UNPACK_ROW_LENGTH,h.width),F.pixelStorei(P.UNPACK_IMAGE_HEIGHT,h.height),F.pixelStorei(P.UNPACK_SKIP_PIXELS,l),F.pixelStorei(P.UNPACK_SKIP_ROWS,u),F.pixelStorei(P.UNPACK_SKIP_IMAGES,d);let w=e.isDataArrayTexture||e.isData3DTexture,T=t.isDataArrayTexture||t.isData3DTexture;if(e.isDepthTexture){let n=I.get(e),r=I.get(t),h=I.get(n.__renderTarget),g=I.get(r.__renderTarget);F.bindFramebuffer(P.READ_FRAMEBUFFER,h.__webglFramebuffer),F.bindFramebuffer(P.DRAW_FRAMEBUFFER,g.__webglFramebuffer);for(let n=0;n<c;n++)w&&(P.framebufferTextureLayer(P.READ_FRAMEBUFFER,P.COLOR_ATTACHMENT0,I.get(e).__webglTexture,i,d+n),P.framebufferTextureLayer(P.DRAW_FRAMEBUFFER,P.COLOR_ATTACHMENT0,I.get(t).__webglTexture,a,m+n)),P.blitFramebuffer(l,u,l+o,u+s,f,p,f+o,p+s,P.DEPTH_BUFFER_BIT,P.NEAREST);F.bindFramebuffer(P.READ_FRAMEBUFFER,null),F.bindFramebuffer(P.DRAW_FRAMEBUFFER,null)}else if(i!==0||e.isRenderTargetTexture||I.has(e)){let n=I.get(e),r=I.get(t);F.bindFramebuffer(P.READ_FRAMEBUFFER,se),F.bindFramebuffer(P.DRAW_FRAMEBUFFER,ce);for(let e=0;e<c;e++)w?P.framebufferTextureLayer(P.READ_FRAMEBUFFER,P.COLOR_ATTACHMENT0,n.__webglTexture,i,d+e):P.framebufferTexture2D(P.READ_FRAMEBUFFER,P.COLOR_ATTACHMENT0,P.TEXTURE_2D,n.__webglTexture,i),T?P.framebufferTextureLayer(P.DRAW_FRAMEBUFFER,P.COLOR_ATTACHMENT0,r.__webglTexture,a,m+e):P.framebufferTexture2D(P.DRAW_FRAMEBUFFER,P.COLOR_ATTACHMENT0,P.TEXTURE_2D,r.__webglTexture,a),i===0?T?P.copyTexSubImage3D(v,a,f,p,m+e,l,u,o,s):P.copyTexSubImage2D(v,a,f,p,l,u,o,s):P.blitFramebuffer(l,u,l+o,u+s,f,p,f+o,p+s,P.COLOR_BUFFER_BIT,P.NEAREST);F.bindFramebuffer(P.READ_FRAMEBUFFER,null),F.bindFramebuffer(P.DRAW_FRAMEBUFFER,null)}else T?e.isDataTexture||e.isData3DTexture?P.texSubImage3D(v,a,f,p,m,o,s,c,g,_,h.data):t.isCompressedArrayTexture?P.compressedTexSubImage3D(v,a,f,p,m,o,s,c,g,h.data):P.texSubImage3D(v,a,f,p,m,o,s,c,g,_,h):e.isDataTexture?P.texSubImage2D(P.TEXTURE_2D,a,f,p,o,s,g,_,h.data):e.isCompressedTexture?P.compressedTexSubImage2D(P.TEXTURE_2D,a,f,p,h.width,h.height,g,h.data):P.texSubImage2D(P.TEXTURE_2D,a,f,p,o,s,g,_,h);F.pixelStorei(P.UNPACK_ROW_LENGTH,y),F.pixelStorei(P.UNPACK_IMAGE_HEIGHT,b),F.pixelStorei(P.UNPACK_SKIP_PIXELS,x),F.pixelStorei(P.UNPACK_SKIP_ROWS,S),F.pixelStorei(P.UNPACK_SKIP_IMAGES,C),a===0&&t.generateMipmaps===!0&&t.mipmapsAutoUpdate===!0&&P.generateMipmap(v),F.unbindTexture()},this.initRenderTarget=function(e){I.get(e).__webglFramebuffer===void 0&&Be.setupRenderTarget(e)},this.initTexture=function(e){e.isCubeTexture?Be.setTextureCube(e,0):e.isData3DTexture?Be.setTexture3D(e,0):e.isDataArrayTexture||e.isCompressedArrayTexture?Be.setTexture2DArray(e,0):Be.setTexture2D(e,0),F.unbindTexture()},this.resetState=function(){le=0,ue=0,N=null,F.reset(),st.reset()},typeof __THREE_DEVTOOLS__<`u`&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent(`observe`,{detail:this}))}get coordinateSystem(){return Je}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(e){this._outputColorSpace=e;let t=this.getContext();t.drawingBufferColorSpace=Bt._getDrawingBufferColorSpace(e),t.unpackColorSpace=Bt._getUnpackColorSpace()}},Ml=[`g-daten`,`g-filter`,`ebenen`,`argus`,`pruefung`],Nl=(e,t)=>t.find(t=>t===e);function Pl(e){let t=new URLSearchParams(e);if(![`modus`,`quelle`,`zentrum`,`suche`,`reiter`,`zeit`,`zeitmodus`,`demo`].some(e=>t.has(e)))return null;let n=t.get(`demo`)===`1`?`demo`:t.get(`quelle`),r=Number(t.get(`zeit`));return{quelle:n===null?void 0:n===`demo`?`demo`:`dr4`,zentrum:Nl(t.get(`zentrum`),[`sonne`,`sgra`]),zeitmodus:Nl(t.get(`zeitmodus`),[`nah`,`kosmisch`]),reiter:Nl(t.get(`reiter`),Ml),suche:t.get(`suche`)?.slice(0,200)||void 0,zeit:Number.isFinite(r)&&r!==0?r:void 0,ohnePanel:t.get(`panel`)===`0`,drehen:t.get(`drehen`)!==`0`&&void 0}}function Fl(e){let t=new URLSearchParams({lang:e.sprache,quelle:e.quelle,zentrum:e.zentrum});return e.suche&&t.set(`suche`,e.suche),e.zeitmodus!==`nah`&&t.set(`zeitmodus`,e.zeitmodus),e.zeit&&t.set(`zeit`,String(Math.round(e.zeit))),e.reiter&&e.reiter!==Ml[0]&&t.set(`reiter`,e.reiter),e.drehen||t.set(`drehen`,`0`),t.toString()}var Il=[[-.35,3e4],[-.1,15e3],[0,9700],[.25,8e3],[.5,6600],[.82,5770],[1,5300],[1.4,4500],[1.84,3900],[2.5,3400],[3,3150],[4,2800],[5,2400]];function Ll(e){let t=Il;if(e<=t[0][0])return t[0][1];for(let n=1;n<t.length;n++)if(e<=t[n][0]){let r=(e-t[n-1][0])/(t[n][0]-t[n-1][0]);return t[n-1][1]+r*(t[n][1]-t[n-1][1])}return t[t.length-1][1]}function Rl(e){let t=e/100,n,r,i;t<=66?(n=255,r=99.4708025861*Math.log(t)-161.1195681661,i=t<=19?0:138.5177312231*Math.log(t-10)-305.0447927307):(n=329.698727446*(t-60)**-.1332047592,r=288.1221695283*(t-60)**-.0755148492,i=255);let a=e=>Math.min(255,Math.max(0,e))/255;return[a(n),a(r),a(i)]}function zl(e){return e===null||!Number.isFinite(e)?[.8,.8,.85]:Rl(Ll(e))}var Bl=[[.27,0,.33],[.28,.32,.55],[.13,.57,.55],[.37,.79,.38],[.99,.91,.14]];function Vl(e){let t=Math.min(1,Math.max(0,e))*(Bl.length-1),n=Math.min(Bl.length-2,Math.floor(t)),r=t-n;return[0,1,2].map(e=>Bl[n][e]+r*(Bl[n+1][e]-Bl[n][e]))}var Hl={infrarot_ueberschuss:`#ff5b5b`,infrarot_offen:`#e08a6a`,unsichtbare_begleiter:`#5e9bff`,schnelllaeufer:`#4fd18b`,hr_sonderlinge:`#d9c24a`},Ul=`#c58cff`,Wl=`#ffffff`,Gl=`#ff8ad4`;function Kl(e){let t=parseInt(e.slice(1),16);return[(t>>16&255)/255,(t>>8&255)/255,(t&255)/255]}function ql(e){return e===null?`#b9a6ff`:e>1500?`#ff7a45`:e>800?`#ffb36b`:e>350?`#e8c99a`:e>180?`#5fd3a5`:e>100?`#6fb6ff`:`#b8d8ff`}var Jl=[`infrarot_ueberschuss`,`unsichtbare_begleiter`,`schnelllaeufer`,`hr_sonderlinge`],Yl=[...Jl.map(e=>Hl[e]),Wl,Ul,Hl.infrarot_offen,Gl],Xl=[...Jl.map((e,t)=>[e,1<<t]),[`infrarot_offen`,32]],Zl=[.36,.34,.33];function Ql(e,t){let n=new Float32Array(e.anzahl),r=new Float32Array(e.anzahl),i=Jl.reduce((e,n,r)=>t.ebenen.has(n)?e|1<<r:e,0),a=t.ebenen.has(`infrarot_offen`);for(let o=0;o<e.anzahl;o++){let s=e.flags[o]&i,c=-1;s?c=s&s-1?4:Math.log2(s):a&&e.flags[o]&32?c=6:t.ebenen.has(`argus`)&&e.argus[o]?c=7:t.ebenen.has(`planeten`)&&e.planeten[o]>0&&(c=5),n[o]=c;let l=t.hervorgehoben?t.hervorgehoben.has(o):!t.nurMarkierte||c>=0;r[o]=t.unzuverlaessigAus&&e.flags[o]&16?0:l?1:.1}return{marker:n,sicht:r}}function $l(e,t){if(t&16)return`rgb(105,100,96)`;for(let e=0;e<Jl.length;e++)if(e!==1&&t&1<<e)return Hl[Jl[e]];let[n,r,i]=zl(e);return`rgb(${Math.round(n*220)},${Math.round(r*220)},${Math.round(i*235)})`}var eu=class e{werte;haelften;constructor(e){this.werte=e,this.haelften=new Int32Array(e.buffer,e.byteOffset,e.length*2)}static aus(t){return new e(BigInt64Array.from(t,BigInt))}get length(){return this.werte.length}at(e){return this.werte[e].toString()}indexOf(e){return this.stellen([e]).get(e)??-1}stellen(e){let t=new Map,n=0;for(let r of new Set(e)){if(!/^\d{1,19}$/.test(r))continue;let[e,i]=new Int32Array(BigInt64Array.of(BigInt(r)).buffer);t.set(e,[...t.get(e)??[],[i,r]]),n++}let r=new Map,i=this.haelften;for(let e=0;e<i.length&&r.size<n;e+=2)for(let[n,a]of t.get(i[e])??[])n===i[e+1]&&!r.has(a)&&r.set(a,e/2);return r}ergaenzt(t,n){let r=new BigInt64Array(this.length+n.length);return r.set(this.werte),n.forEach((e,n)=>{r[this.length+n]=t.werte[e]}),new e(r)}},tu={f4:4,f8:8,i8:8,u1:1,i4:4};function nu(e){let t=new DataView(e).getUint32(0,!0),n=JSON.parse(new TextDecoder().decode(new Uint8Array(e,4,t))),r={},i=4+t;for(let t of n.spalten){let n=Math.ceil(i/8)*8;r[t.name]=t.typ===`f4`?new Float32Array(e,n,t.anzahl):t.typ===`f8`?new Float64Array(e,n,t.anzahl):t.typ===`i8`?new BigInt64Array(e,n,t.anzahl):t.typ===`i4`?new Int32Array(e,n,t.anzahl):new Uint8Array(e,n,t.anzahl),i=n+t.anzahl*tu[t.typ]}return{kopf:n,spalten:r}}var ru={id:`i8`,x:`f4`,y:`f4`,z:`f4`,vx:`f4`,vy:`f4`,vz:`f4`,bp_rp:`f4`,abs_g:`f4`,distanz_pc:`f4`,ruwe:`f4`,ir_farbe:`f4`,fidelity:`f4`,flags:`u1`,rv_bekannt:`u1`,planeten:`u1`,argus:`u1`};function iu(e,t){let n=new Map(e.spalten.map(e=>[e.name,e.typ])),r=Object.entries(ru).filter(([r,i])=>n.get(r)!==i||t[r]?.length!==e.anzahl).map(([e])=>e);if(r.length)throw Error(`Sterndaten unvollständig: ${r.join(`, `)}`);return t}var au={"kopf.keinDatensatz":`kein Datensatz geladen`,"kopf.epoche":`Epoche`,"kopf.suche":`Objekt / Gaia-ID`,"kopf.exportTitel":`Alle Ergebnisse + Metadaten als ZIP`,"kopf.export":`Export`,"kopf.anmeldenTitel":`Beim Gaia-Archiv anmelden (eigene Warteschlange)`,"kopf.anmelden":`Anmelden`,"kopf.spracheTitel":`Switch to English`,"kopf.spracheKnopf":`EN`,"kopf.hilfeTitel":`Hilfe (H)`,"reiter.g-daten":`Daten`,"reiter.g-filter":`Filter`,"reiter.ebenen":`Ebenen`,"reiter.pruefung":`Prüfung`,"reiter.argus":`Argus`,"argus.titel":`Argus`,"argus.frage":`Frage an Argus`,"argus.meldungen":`Meldungen`,"argus.staub":`Staub`,"argus.staubInfo":`Leuchtet der Stern bei 12 oder 22 µm (W3, W4) heller, als seine übrigen Messwerte erwarten lassen? Häufigste Gründe: warmer Staub, eine Galaxie hinter dem Stern oder eine Bildstörung.`,"argus.infrarot":`Nahes Infrarot`,"argus.infrarotInfo":`Passen J, H, Ks, W1 und W2 zum sichtbaren Licht? Gemeldet wird beides, zu hell und zu schwach. Auffällig sind oft kühle Begleiter, junge Sterne und verschmolzene Nachbarn.`,"argus.licht":`Sichtbares Licht`,"argus.lichtInfo":`Passen Farbe, Farbgüte und absolute Helligkeit zu den übrigen Werten?`,"argus.lichtGrenze":`Ungewöhnliche Farben erkennt Argus gut. Ob ein Stern für seine Farbe zu schwach oder zu hell ist, beurteilt er nur unzuverlässig.`,"argus.bewegung":`Bewegung`,"argus.bewegungInfo":`Passen Tempo, RUWE und das Rauschen der Positionsmessung zum Stern? Hohe Werte deuten oft auf einen Begleiter, hohes Tempo auf einen Halo-Stern.`,"argus.seltenheit":`Seltener Typ`,"argus.seltenheitInfo":`Wie einsam liegt der Stern auf der inneren Sternkarte von Argus, verglichen mit ähnlich gut gemessenen Sternen? Seltene Typen wie kataklysmische Veränderliche stehen oben. Einen einzelnen auffälligen Messwert gibt es hier nicht.`,"argus.inKarte":`Alle Meldungen in der Karte zeigen`,"argus.rangliste":`Rangliste`,"argus.passend":`{n} von {alle}`,"argus.nurNeue":`Nur, was kein Detektor meldet`,"argus.nurHeller":`Nur, was heller ist als erwartet`,"argus.zahlInfo":`So viele der ersten 3 000 Plätze passen zu den Einstellungen`,"argus.ohneStoerung":`Ohne mögliche Bildstörung`,"argus.hervor":`Liste in der Karte hervorheben`,"argus.hervorgehoben":`{n} Sterne der Liste hervorgehoben.`,"argus.laedt":`lade Rangliste …`,"argus.leer":`Kein Stern passt zu diesen Einstellungen.`,"argus.guete":`Wie gut ist Argus?`,"argus.gueteText":`Gefundene künstliche Auffälligkeiten, geprüft an {n} Sternen, die Argus nie gelernt hat (Verdunkelung: 20 000 andere Sterne).`,"argus.gStaub":`W3 und W4 heller um 0,5 / 1 / 2 mag`,"argus.gWise":`alle WISE-Bänder heller um 0,2 / 0,5 mag`,"argus.gVertauscht":`ein Messwert vertauscht`,"argus.gDunkel":`verdunkelt um 0,2 / 0,5 / 1 mag`,"argus.gScheiben":`{n} echte Staubscheiben (1 = perfekt, 0,5 = Zufall)`,"argus.gMelde":`gemeldete Sterne, vier Fragen`,"argus.gueteHinweis":`Unter den gemeldeten Sternen sind echte Auffälligkeiten, Messfehler und Bildstörungen. Argus unterscheidet sie nicht.`,"argus.wasFrage":`Wie arbeitet Argus?`,"argus.wasText":`Argus ist ein kleines neuronales Netz, das nur mit den Sternen dieses Katalogs gelernt hat. Es verdeckt einen Messwert, sagt ihn aus den übrigen vorher und vergleicht. Je Frage meldet es etwa einen von 1 000 Sternen. Jeden Stern beurteilen zwei Netze, die ihn beim Lernen nie gesehen haben.`,"argus.fehlt":`Das Datenpaket von Argus ist nicht installiert. Die übrige App funktioniert ohne Einschränkung.`,"argus.prueft":`Argus prüft …`,"argus.gemeldet":`Argus meldet diesen Stern`,"argus.keineMeldung":`Argus findet hier nichts Auffälliges. Das heißt nicht, dass der Stern gewöhnlich ist.`,"argus.nichtBeurteilbar":`Nicht beurteilbar.`,"argus.nichtBeurteilbarKurz":`nicht beurteilbar`,"argus.grundDemo":`Dieser Stern ist künstlich. Argus urteilt nur über echte Sterne.`,"argus.grundWeit":`Argus kennt nur Sterne bis 250 pc.`,"argus.grundPaket":`Für diesen Stern enthält das Datenpaket kein Urteil.`,"argus.grundFarbe":`Die Farbe BP−RP fehlt.`,"argus.grundInfrarot":`Weniger als drei Infrarotwerte sind gemessen.`,"argus.grundBegleit":`Die Messbedingungen liegen außerhalb dessen, was Argus gelernt hat.`,"argus.grundW3":`W3 und W4 sind nicht gemessen.`,"argus.grundMesslage":`Zu wenige ähnlich gemessene Sterne zum Vergleichen.`,"argus.platz":`Platz {n}`,"argus.als":`{p} %`,"argus.auffaelligAls":`Auffälliger als {p} % der Vergleichssterne.`,"argus.balkenInfo":`So viel Prozent der Vergleichssterne sind weniger auffällig. Die Mitte des Balkens ist die Meldegrenze (99,9 %).`,"argus.begruendung":`{name} = {gemessen}, erwartet {erwartet} ({von} bis {bis}): {abweichung}`,"argus.heller":`{d} heller`,"argus.schwaecher":`{d} schwächer`,"argus.roeter":`{d} röter`,"argus.blauer":`{d} blauer`,"argus.hoeher":`{d} höher`,"argus.niedriger":`{d} niedriger`,"argus.seltenText":`Nur wenige Sterne mit ähnlicher Messlage liegen auf der inneren Karte so einsam.`,"argus.vorsicht":`Vorsicht:`,"argus.stoerKurz":`Bild prüfen`,"argus.stoerAusgedehnt":`Die Infrarotquelle ist ausgedehnt, also vielleicht ein Nebel oder eine Galaxie.`,"argus.stoerNachbar":`Eine zweite Infrarotquelle steht näher als 15 Bogensekunden.`,"argus.stoerWise":`WISE vermerkt eine mögliche Bildstörung bei W3 oder W4.`,"argus.auch":`Dasselbe meldet: {namen}.`,"argus.andererGrund":`Ein klassischer Detektor meldet den Stern aus einem anderen Grund.`,"argus.nurArgus":`Kein klassischer Detektor meldet diesen Stern.`,"argus.nurDetektor":`Nur der klassische Detektor meldet ihn: {namen}.`,"argus.uebrige":`Übrige Fragen`,"argus.alleFragen":`Alle fünf Fragen`,"argus.aehnliche":`Ähnliche Sterne finden`,"argus.vergleicht":`vergleiche alle Sterne …`,"argus.aehnlicheText":`Die {n} ähnlichsten aus {alle} Sternen, der ähnlichste zuerst. {auch} davon meldet Argus ebenfalls.`,"argus.ebene":`Argus`,"argus.ebeneInfo":`Sterne, die Argus bei mindestens einer Frage meldet. Hat ein Stern schon den Ring eines Detektors, bleibt dessen Farbe.`,"argus.kAbsG":`M_G`,"argus.kRauschen":`Rauschen`,"argus.kTempo":`Tempo`,"argus.kFarbguete":`Farbgüte`,"argus.demoListe":`Die Rangliste zeigt echte Sterne. Zum Öffnen im Reiter „Daten“ zu Gaia DR4 wechseln.`,"argus.mAbsG":`absolute Helligkeit`,"argus.mRauschen":`Positionsrauschen`,"argus.mTempo":`Tempo quer`,"argus.mFarbguete":`Farbgüte C*`,"daten.quelle":`Quelle`,"daten.dr4Info":`echte Messungen`,"daten.demoInfo":`künstlich`,"daten.katalog":`Katalog`,"daten.stufeFrage":`Was sind die drei Schichten?`,"daten.stufeText":`<b>Sonnenumgebung:</b> alle genau gemessenen Sterne bis 250 pc, mit Infrarot – hier laufen die Detektoren.<br><b>Helle Sterne:</b> heller als G&nbsp;=&nbsp;9 am ganzen Himmel.<br><b>Zufalls-Stichprobe:</b> quer durch die ganze Galaxis.<br>Jede Schicht wird in 192 Himmelskacheln geladen; anhalten geht jederzeit, Geladenes bleibt.`,"filter.vorlagen":`Vorlagen`,"filter.schichten":`Schichten`,"filter.bereiche":`Bereiche`,"filter.leerEgal":`leer = egal`,"filter.treffer":`Detektor-Treffer`,"filter.entfernung":`Entfernung`,"filter.entf_alle":`alle Entfernungen`,"filter.entf_parallaxe":`nur direkt gemessene (Parallaxe)`,"filter.entf_bailer_jones":`nur geschätzte (Bailer-Jones)`,"filter.nurRv":`Nur mit Radialgeschwindigkeit`,"filter.anwenden":`Anwenden`,"filter.zuruecksetzen":`Zurücksetzen`,"filter.export":`Gefilterte Sterne exportieren`,"ebenen.bezug":`Bezugspunkt`,"ebenen.sonne":`Sonne`,"ebenen.objekte":`Objekte`,"ebenen.echteKataloge":`echte Kataloge`,"ebenen.ladeKataloge":`lade Kataloge …`,"ebenen.schema":`Schema der Milchstraße (Modell)`,"ebenen.detektoren":`Detektoren`,"ebenen.nurMarkierte":`Nur markierte Sterne zeigen`,"ebenen.einfaerben":`Einfärben nach`,"ebenen.farbeZeigt":`Farbe zeigt`,"ebenen.groesseZeigt":`Größe zeigt`,"ebenen.darstellung":`Darstellung`,"ebenen.helligkeitTitel":`Korrektur zur automatischen Belichtung (wie bei einer Kamera): nach rechts heller – z. B. um in der Galaxis-Totale die Scheibe sichtbar zu machen`,"ebenen.helligkeit":`Helligkeit`,"ebenen.sterngroesse":`Sterngröße`,"ebenen.leuchten":`Leuchten`,"ebenen.milchstrasse":`Milchstraße`,"ebenen.ringe":`Entfernungsringe`,"ebenen.drehen":`Automatisch drehen`,"ebenen.unzuverlTitel":`Sterne mit unglaubwürdiger Messung (grau) ganz ausblenden`,"ebenen.unzuverl":`Unzuverlässige Messungen ausblenden`,"pruef.liste":`Prüfliste`,"pruef.uebernehmenTitel":`Alle Infrarot-Treffer der aktuellen Ansicht in die Prüfliste`,"pruef.uebernehmen":`IR übernehmen`,"pruef.pruefenTitel":`Alle noch nicht geprüften Kandidaten automatisch prüfen`,"pruef.pruefen":`Prüfen`,"pruef.kandidaten":`Kandidaten`,"pruef.herkunftTitel":`Welche Kandidaten gezeigt werden: Demo-Kandidaten gehören nicht zu echten Gaia-Daten`,"pruef.herkunft_ansicht":`Herkunft: passend zur Ansicht`,"pruef.herkunft_echt":`Herkunft: nur echte Gaia-Daten`,"pruef.herkunft_demo":`Herkunft: nur Demo`,"pruef.herkunft_alle":`Herkunft: alle`,"pruef.filter_alle":`Alle`,"pruef.filter_ungeprueft":`Ungeprüft`,"pruef.filter_u_ungeklaert":`Automatisch: ungeklärt`,"pruef.filter_u_wahrscheinlich_artefakt":`Automatisch: Artefakt`,"pruef.filter_u_wahrscheinlich_natuerlich":`Automatisch: natürlich`,"pruef.filter_offen":`Status: offen`,"pruef.filter_ungeklaert":`Status: ungeklärt`,"pruef.filter_natuerlich":`Status: natürlich erklärt`,"pruef.filter_artefakt":`Status: Artefakt`,"pruef.filter_verworfen":`Status: verworfen`,"pruef.csv":`Prüfliste als CSV`,"pruef.wasFrage":`Was wird geprüft?`,"pruef.wasText":`Lokal: Lage zur Milchstraßen-Ebene, Entwicklungsstand (Hauptreihe/jung/Riese), Doppelstern (RUWE), WISE-Messqualität. Im Archiv (zwei Abfragen für alle Kandidaten): Ist die WISE-Quelle ausgedehnt (Galaxie)? Ist die Zuordnung Gaia–WISE eindeutig? Ist das W3/W4-Signal stark genug? Gibt es helle Nachbarn innerhalb der WISE-Auflösung? Hält Gaia die Quelle für eine Galaxie? Ist sie veränderlich? Dazu SIMBAD: Ist der Stern als natürliche Infrarotquelle bekannt (junger Stern, AGB-Stern, Be-Stern …)?`,"werkzeug.fokusTitel":`Lupe: Sterne rund um den Mauszeiger hervorheben (Taste F)`,"werkzeug.fokus":`◎ Fokus`,"werkzeug.lassoTitel":`Eine Sterngruppe frei umkreisen (Taste L)`,"werkzeug.linkTitel":`Link zu dieser Ansicht kopieren (Taste C)`,"werkzeug.link":`⧉ Link`,"werkzeug.linkKopiert":`Link zu dieser Ansicht kopiert.`,"werkzeug.linkFehler":`Kopieren nicht möglich. Link: {url}`,"hud.ziel":`Ziel`,"hud.abstand":`Abstand`,"hud.blickL":`Blick l`,"hud.blickB":`Blick b`,"hr.titel":`HR-Diagramm`,"hr.bedienung":`Klick: Stern · Ziehen: Gruppe`,"hr.aufhebenTitel":`Auswahl aufheben`,"hr.aufheben":`✕ Auswahl`,"hr.klappen":`Ein-/Ausklappen`,"zeit.abspielen":`Abspielen (Leertaste)`,"zeit.titel":`Zeitachse`,"zeit.wertTitel":`relativ zur Gaia-Messung (Epoche 2017,5)`,"zeit.modusTitel":`Nah: geradlinig, genau. Kosmisch: Bahnen um das galaktische Zentrum, für jeden Stern einzeln berechnet.`,"zeit.nah":`Nah`,"zeit.kosmisch":`Kosmisch`,"zeit.tempoTitel":`Geschwindigkeit`,"zeit.kameraTitel":`Kamera bei laufender Zeit: mitfliegen (mit Stern/Sonne), mitdrehen (Anker steht still im Bild – für Videos) oder fest im Raum`,"zeit.kamera_mitfliegen":`Mitfliegen`,"zeit.kamera_mitdrehen":`Mitdrehen (Video)`,"zeit.kamera_fest":`Fest im Raum`,"zeit.heuteTitel":`Zurück zu heute`,"zeit.heute":`Heute`,"start.titel":`Anomalie-Suche in der Milchstraße`,"start.einleitung":`3D-Karte mit Messungen der ESA-Raumsonde Gaia. Vier Detektoren suchen nach Auffälligkeiten: Infrarot-Überschuss, unsichtbare Begleiter, Schnellläufer und HR-Sonderlinge – zu jedem Treffer wird die wahrscheinlichste natürliche Erklärung angezeigt.`,"start.galaxis":`Galaxis`,"start.galaxisInfo":`Echte Gaia-Daten (DR4), Kataloge, Filter`,"start.demoInfo":`künstliche Galaxis, ohne Archiv – gleiche Funktionen`,"start.hinweis":`Ein Treffer bedeutet „statistisch ungewöhnlich“ – nicht „unerklärlich“.`,"anm.titel":`Archiv-Zugang`,"anm.text":`Mit deinem ESA-Cosmos-Konto bekommst du eine <b>eigene Warteschlange</b> statt der gemeinsamen (die an Release-Tagen voll ist). Noch kein Konto? <a href="https://www.cosmos.esa.int/web/gaia-users/register" target="_blank" rel="noopener">Registrieren ↗</a>`,"anm.benutzer":`Benutzername`,"anm.passwort":`Passwort`,"anm.augeTitel":`Passwort anzeigen/verbergen`,"anm.augeAria":`Passwort anzeigen`,"anm.los":`Anmelden & speichern`,"anm.ab":`Abmelden & Zugangsdaten löschen`,"anm.hinweis":`Die App prüft die Daten sofort beim ESA-Archiv und speichert sie nur, wenn sie stimmen – lokal in <code>zugang_gaia.txt</code> im Projektordner (Klartext, so verlangt es astroquery). Die Datei nicht weitergeben oder hochladen.`,"hilfe.bedienung":`Bedienung`,"hilfe.taste0":`<kbd>Linke Maustaste</kbd> ziehen: drehen`,"hilfe.taste1":`<kbd>Rechte Maustaste</kbd> ziehen: verschieben`,"hilfe.taste2":`<kbd>Mausrad</kbd> zoomen`,"hilfe.taste3":`<kbd>Klick</kbd> Stern/Objekt: Details`,"hilfe.taste4":`<kbd>Doppelklick</kbd> zum Stern fliegen`,"hilfe.taste5":`<kbd>/</kbd> Suche`,"hilfe.taste6":`<kbd>Leertaste</kbd> Zeitachse abspielen`,"hilfe.taste7":`<kbd>R</kbd> Ansicht zurücksetzen`,"hilfe.taste8":`<kbd>F</kbd> Fokus-Lupe an/aus`,"hilfe.taste9":`<kbd>L</kbd> Lasso: Gruppe umkreisen`,"hilfe.taste10":`<kbd>Esc</kbd> Auswahl aufheben`,"hilfe.taste11":`<kbd>C</kbd> Link zur Ansicht kopieren`,"hilfe.sehen":`Was man sieht`,"hilfe.sehenText":`Jeder Punkt ist ein Stern an seiner gemessenen Position (Entfernung aus der Parallaxe bzw. geschätzt). Farbe = echte Sternfarbe, Größe = Leuchtkraft. Das Band im Hintergrund zeigt die Richtung der Milchstraßen-Ebene (dekorativ, aber richtig ausgerichtet). Farbige Ringe markieren Detektor-Treffer, violette Ringe Sterne mit Exoplaneten.`,"hilfe.zeitText":`Die <b>Zeitachse</b> bewegt jeden Stern geradlinig entlang seiner gemessenen Geschwindigkeit – über einige 100 000 Jahre eine gute Näherung. Ohne gemessene Radialgeschwindigkeit fehlt die Bewegung entlang der Sichtlinie.`,"hilfe.wissenschaft":`Wissenschaftliche Einordnung`,"hilfe.wissenschaftText":`Ein Treffer heißt „statistisch ungewöhnlich“, nicht „unerklärlich“. Infrarot-Überschüsse stammen fast immer von Staubscheiben, jungen Sternen oder Hintergrundgalaxien. Kandidaten immer in SIMBAD/ESASky und weiteren Katalogen prüfen.`,"hilfe.quellen":`Quellen`,"zeit.hinweisNah":`{p} % der Sterne: nur Querbewegung bekannt`,"meldung.kandidatNichtGeladen":`Dieser Kandidat ist in der aktuellen Ansicht nicht geladen (anderer Katalog oder Filter) – zeige seine Position.`,"legende.heiss":`heiß · blau`,"legende.kuehl":`kühl · rot`,"legende.log":`logarithmisch`,"legende.unbekannt":`dunkelgrau = unbekannt · Skala: 2.–98. Perzentil`,"ebenen.planeten":`Sterne mit Planeten`,"ebenen.planetenInfo":`Bekannte Exoplaneten aus dem NASA Exoplanet Archive.`,"ebenen.natuerlichMeist":`Natürliche Erklärung:`,"ebenen.mehrfach":`Mehrfach auffällig`,"ebenen.mehrfachInfo":`Weißer Ring: mehrere eingeschaltete Detektoren gleichzeitig.`,"ebenen.unzuverlaessig":`Messung unzuverlässig (grau)`,"ebenen.unzuverlaessigInfo":`Position vermutlich falsch (Vertrauenswert zu niedrig). Zählt bei keinem Detektor mit. Ausblendbar unter „Darstellung“.`,"ebenen.zahlenInfo":`Zahlen = Treffer unter den gerade geladenen Sternen. Detektoren laufen nur in der Schicht „Sonnenumgebung“ (genaue Entfernungen + Infrarot) – alle Treffer zeigt Filter → „Nur Auffällige“.`,"panel.stern":`Stern`,"panel.ladeDetails":`lade Details …`,"tooltip.planet":`{n} Planet`,"tooltip.planeten":`{n} Planeten`,"einheit.ae":`AE`,"einheit.tage":`Tage`,"meldung.hrBereich":`{n} Sterne im HR-Bereich hervorgehoben.`,"ebenen.sternfarbe":`Sternfarbe (wie fürs Auge)`,"ebenen.groesseLeuchtkraft":`Leuchtkraft (Standard)`,"ebenen.groesseGleich":`alle gleich groß`,"meldung.lassoLeer":`Im Lasso liegt kein sichtbarer Stern.`,"meldung.prueflisteNeu":`{neu} neu in der Prüfliste.`,"meldung.prueflisteNeuVorhanden":`{neu} neu in der Prüfliste, {vorhanden} waren schon drin.`,"zeit.tempoNah":`{n} J/s`,"zeit.bezugNah":`relativ zu J2017.5`,"zeit.tempoMio":`{n} Mio. J/s`,"zeit.skalaMrd":`{v} Mrd.`,"zeit.skalaMio":`{v} Mio.`,"zeit.bezugKosmisch":`Ruhesystem der Milchstraße · Potential McMillan 2017`,"zeit.genauigkeit":`Ort typisch auf ±{mit} bekannt, ohne Radialgeschwindigkeit ±{ohne}`,"zeit.hinweisKosmisch":`Gezeigt sind die Sterne, die HEUTE um die Sonne stehen: Mit leicht verschiedenen Umlaufzeiten waren sie früher über die Galaxis verteilt und laufen künftig wieder auseinander – darum treffen sie sich bei 0. Die Grafikkarte löst für jeden Stern die Bewegungsgleichung im Massenmodell der Milchstraße von McMillan (2017), demselben wie bei „Bahn berechnen“. Das Modell ist achsensymmetrisch und zeitlich konstant (ohne Balken und Spiralarme). Sterne ohne gemessene Radialgeschwindigkeit: Bewegung entlang der Sichtlinie wie die Sonne. Objekte ohne Bewegungsdaten ab 1 Mio. Jahren ausgeblendet. Die Ortsangabe neben der Zeit stammt aus den Messfehlern echter Sterne; Balken und Spiralarme der Milchstraße sind nicht im Modell, der wahre Fehler ist also größer.`,"hud.sonne":`SONNE`,"meldung.serverWeg":`Server nicht erreichbar: {fehler}`,"zeit.mrdJahre":`{n} Mrd. Jahre`,"zeit.mioJahre":`{n} Mio. Jahre`,"zeit.jahre":`{n} Jahre`,"zeit.mrdJahreKurz":`{n} Mrd.`,"zeit.mioJahreKurz":`{n} Mio.`,"zeit.tagStunden":`{tage} Tag {h} h`,"zeit.tageStunden":`{tage} Tage {h} h`,"wert.zuLichtschwach":`zu lichtschwach`,"wert.zuHell":`zu hell`,"wert.wzBereich":`Weißer-Zwerg-Bereich`,"wert.unterHauptreihe":`unter jeder Hauptreihe`,"wert.extremSchnell":`extrem schnell`,"wert.haloStern":`Halo-Stern`,"treffer.nachbarn":`{n} Nachbarn`,"treffer.irBasis":`verglichen über {basis}`,"treffer.aufHauptreihe":`liegt auf der Hauptreihe`,"treffer.nichtHauptreihe":`liegt NICHT auf der Hauptreihe`,"treffer.schnell3d":`Kategorie: {kategorie} · gegen den lokalen Ruhestandard (volle 3D-Geschwindigkeit)`,"treffer.schnellQuer":`Kategorie: {kategorie} · gegen den lokalen Ruhestandard (nur quer gemessen – Untergrenze)`,"treffer.ruweSchwelle":`Schwelle für diese Helligkeit: RUWE {s}`,"treffer.sicherheit":`Sicherheit {p} % (Anteil der Ziehungen innerhalb der Messfehler, in denen der Stern auffällig bleibt)`,"treffer.hintergrund":`{mag} mag heller als erwartet. Eine Galaxie genau dahinter könnte das vortäuschen: Für diesen einen Stern ist das unwahrscheinlich ({p}), bei allen geprüften Sternen zusammen sind aber rund <b>{faelle} der {treffer}</b> mindestens so starken Treffer so zu erwarten`,"treffer.hintergrundEbene":`nahe der Milchstraßenebene unsicher: Die Zahl der Quellen schwankt örtlich stark, und flächig leuchtender Staub ist nicht mitgezählt`,"treffer.unter1":`weniger als 1 %`,"treffer.nurProzent":`nur {p} %`,"treffer.versatz":`<b>Die WISE-Quelle liegt auffällig neben dem Stern</b> ({p} der gleich hellen Sterne liegen weiter daneben) – spricht für eine zweite Quelle`,"treffer.photosphaereJa":`{m} mag über der Sternoberfläche (Farbtabelle Pecaut & Mamajek 2013, rote Zwerge: BT-Settl-Modelle) – bestätigt`,"treffer.photosphaereNein":`{m} mag über der Sternoberfläche (Farbtabelle Pecaut & Mamajek 2013, rote Zwerge: BT-Settl-Modelle) – innerhalb der Messfehler`,"treffer.fehlalarm":`Fehlalarm-Wahrscheinlichkeit {p} % (lokale fdr nach Efron 2004; q = {q} %)`,"treffer.pmaJa":`Hipparcos–Gaia bestätigt: Bewegungsanomalie mit S/N {snr} (Kervella et al. 2022)`,"treffer.pmaNein":`Hipparcos–Gaia: keine bedeutsame Bewegungsanomalie (S/N {snr}; sieht v. a. weitere Bahnen)`,"treffer.qGesamt":`über alle vier Detektoren geprüft: q = {q} (Benjamini-Hochberg)`,"treffer.pKombiniert":`mehrere Detektoren zusammen: p = {p} (Fisher, setzt unabhängige Tests voraus)`,"treffer.wackeln":`Wackeln: {mas} mas je Messung, das sind {ae} AE – der Begleiter kreist weiter entfernt als das`,"treffer.ruweHoehe":`{h} mag zur Hauptreihe – der Begleiter leuchtet nicht sichtbar mit (gewöhnliche Doppelsterne mit hellem Partner stehen bis 0,75 mag darüber und werden nicht gemeldet)`,"treffer.hrVerdunkelt":`{m} mag tiefer als jede Hauptreihe, die Alter und Metallgehalt erlauben ([M/H] ≥ {mh}, PARSEC-Modelle) – {s} σ`,"treffer.hrPaar":`Ks ist {m} mag zu rot für diese Farbe: sehr wahrscheinlich ein <b>Weißer Zwerg mit rotem Zwerg</b>, die als ein Punkt erscheinen`,"treffer.hrFarbeNormal":`Die Infrarotfarbe ist normal – kein versteckter roter Zwerg. <b>Das macht den Stern interessant</b>`,"treffer.hrOhneKs":`Ohne gute Ks-Messung bleibt offen, ob ein Paar aus Weißem und rotem Zwerg dahintersteckt`,"treffer.hrRand":`Am Rand des Diagramms gibt es kaum Vergleichssterne: ein seltener Sterntyp, kein Beweis für etwas Ungewöhnliches`,"vorbehalt.nachbar":`<b>Herkunft offen:</b> Im selben unscharfen Bildpunkt steht ein zweiter Stern`,"vorbehalt.bild":`<b>Herkunft offen:</b> Das Infrarotbild passt nicht zu einem einzelnen Punkt – eine Galaxie, aber auch Staub um den Stern ist möglich`,"vorbehalt.nachweisgrenze":`<b>Herkunft offen:</b> Ohne den Überschuss wäre dieser Stern für WISE unsichtbar. So schwache Sterne gibt es viele, und hinter einigen liegt zufällig eine Galaxie`,"vorbehalt.fremdesLicht":`<b>Herkunft offen:</b> In dieser Gegend leuchtet der Himmel selbst – auch Sterne, die unsichtbar sein müssten`,"treffer.fremd":`Licht einer fremden Quelle statt des Sterns: {p} % (gemessen an den 300 nächsten Sternen, die dort nicht leuchten dürften)`,"galaxis.fremdZeile":`↳ dazu etwa {erwartet}, deren Licht von einer fremden Quelle hinter dem Stern stammt`,"galaxis.darunter":`darunter`,"art.kompakt":`Neutronenstern oder Schwarzes Loch möglich`,"art.dunkel":`dunkel (meist Weißer Zwerg)`,"art.paar":`Sternpaar oder dunkel`,"art.planet":`Planeten`,"art.braunerZwerg":`Braune Zwerge`,"art.stern":`gewöhnliche Sterne`,"art.farbeNormal":`zu dunkel bei normaler Farbe`,"art.ohneKs":`zu dunkel, ohne Infrarot`,"art.selten":`allein im Diagramm`,"art.zwergenpaar":`Weißer Zwerg mit rotem Zwerg`,"art.rand":`seltene Typen am Rand`,"treffer.hrDichte":`{richtung} · im Farben-Helligkeits-Diagramm nur {n} ähnliche Sterne (Staub herausgerechnet)`,"treffer.hrSigma":`{richtung} für seine Farbe`,"tess.titel":`TESS-Kandidaten`,"tess.laedt":`TESS-Katalog wird geladen oder ist gerade nicht erreichbar – beim nächsten Öffnen erneut.`,"tess.demo":`Künstlich (Demo)`,"tess.umlauf":`Umlauf {n} Tage`,"tess.erdradien":`{n} Erdradien`,"tess.abgleich":`Positionsabgleich: {n}″ (Gaia-Position mit Eigenbewegung auf 2000 zurückgerechnet)`,"panel.weisserZwerg":`Weißer Zwerg`,"panel.unzuverlaessig":`Messung unzuverlässig`,"panel.tessKandidat":`TESS-Kandidat`,"panel.schliessen":`Schließen (Esc)`,"panel.demoStern":`Demo-Stern (künstlich)`,"panel.idKopieren":`ID kopieren`,"panel.hinfliegen":`Hinfliegen`,"panel.auffaelligkeiten":`Auffälligkeiten`,"panel.natuerlich":`Wahrscheinlichste natürliche Erklärung:`,"panel.planeten":`Bekannte Planeten`,"panel.nichtTrauen":`<b>Dieser Messung ist nicht zu trauen</b> (Vertrauenswert {v} von 1, Rybizki et al. 2022). Die Parallaxe ist vermutlich falsch – der Stern ist wahrscheinlich viel weiter weg, als er hier erscheint. Er zählt bei keinem Detektor mit.`,"panel.position":`Position & Bewegung`,"panel.entfernungGeschaetzt":`Entfernung (geschätzt*)`,"panel.entfernung":`Entfernung`,"einheit.lj":`Lj`,"panel.parallaxe":`Parallaxe`,"panel.lb":`Galakt. l / b`,"panel.vQuer":`v quer (tangential)`,"panel.vRadial":`v radial`,"panel.rvVerworfen":`verworfen`,"panel.rvVerworfenWert":`Gaia: {v} km/s · Fehlmessung {p} %`,"panel.unbekannt":`unbekannt`,"panel.auffaellig":`auffällig`,"panel.normal":`normal`,"panel.vertrauen":`Vertrauen in die Messung`,"panel.ruweDoppelstern":`leer: Gaia hat die Bewegung als Doppelstern gelöst`,"panel.unzuverlaessigKurz":`unzuverlässig`,"panel.solide":`solide`,"panel.hrAbweichung":`HR-Abweichung`,"panel.helligkeit":`Helligkeit & Farbe`,"panel.gScheinbar":`G (scheinbar)`,"panel.mgAbsolut":`M_G (absolut)`,"panel.wiseQualitaet":`WISE-Qualität`,"panel.bjHinweis":`* Parallaxe zu ungenau für eine direkte Entfernung. Statistische Schätzung nach Bailer-Jones et al. (2021), Spanne = 68-%-Bereich.`,"panel.live":`Live aus den Archiven`,"panel.liveLaedt":`frage SIMBAD und das Gaia-Archiv …`,"panel.weiterPruefen":`Weiter prüfen`,"panel.nichtErreichbar":`Nicht erreichbar: {fehler}`,"panel.simbadTyp":`SIMBAD-Typ`,"panel.spektraltyp":`Spektraltyp`,"panel.simbadUnbekannt":`SIMBAD kennt diesen Stern (noch) nicht.`,"panel.parallaxeFehler":`Parallaxe ± Fehler`,"panel.temperatur":`Temperatur (Gaia)`,"panel.vRadialFehler":`v radial ± Fehler`,"panel.alleSpalten":`Alle {n} Gaia-Spalten`,"panel.keineBahn":`Gaia hat für diesen Stern <b>keine</b> Doppelstern-Bahn veröffentlicht – der hohe RUWE kann trotzdem von einem Begleiter kommen (Bahn zu lang/kurz oder noch nicht ausgewertet).`,"panel.gaiaArchiv":`Gaia-Archiv`,"panel.doppelsternBahn":`Doppelstern-Bahn`,"begleiter.planet":`Begleiter: <b>Planet</b> (unter 13 Jupitermassen)`,"begleiter.brauner_zwerg":`Begleiter: <b>Brauner Zwerg</b>`,"begleiter.stern":`Begleiter: wahrscheinlich ein lichtschwächerer Stern`,"begleiter.paar":`Begleiter ist zu schwer und zu dunkel für einen einzelnen Stern: <b>enges Sternpaar oder etwas Dunkles</b>`,"begleiter.dunkel":`Begleiter ist <b>schwer, aber dunkel</b> – meist ein Weißer Zwerg. Ein Stern oder Sternpaar würde sichtbar mitleuchten`,"begleiter.falsch":` (Irrtum: {p} %)`,"begleiter.kompakt":`Begleiter schwerer als jeder Weiße Zwerg und dunkel – <b>Neutronenstern oder Schwarzes Loch, falls die Bahn stimmt</b>. Solche Lösungen erweisen sich bei Nachbeobachtung oft als falsch`,"doppel.beschleunigung":`Beschleunigung`,"doppel.langeBahn":`Gaia sieht die Bewegung nur als gekrümmte Linie: Der Umlauf dauert länger als die 5½ Jahre Messzeit.`,"doppel.titel":`Doppelstern-Bahn (Gaia)`,"doppel.signifikanz":`Signifikanz {n}`,"doppel.umlauf":`Umlaufzeit`,"doppel.exzentrizitaet":`Exzentrizität`,"doppel.kreis":`0 = Kreis`,"doppel.neigung":`Bahnneigung`,"doppel.massenverhaeltnis":`Massenverhältnis`,"doppel.m1":`Masse sichtbarer Stern`,"doppel.m2":`Masse Begleiter`,"doppel.mindestmasse":`M☉ (Mindestmasse)`,"doppel.dunkel":`<b>Begleiter schwerer als der sichtbare Stern, aber kaum Licht</b> – Kandidat für einen dunklen Begleiter (Weißer Zwerg, Neutronenstern, Schwarzes Loch – so wurde Gaia BH1 gefunden). Viele solche Lösungen erweisen sich bei Nachbeobachtung als fehlerhaft.`,"planet.exo":`Exoplanet`,"planet.gestein":`Gesteinsplanet (erdähnliche Größe)`,"planet.superErde":`Super-Erde / Mini-Neptun`,"planet.neptun":`Neptun-ähnlich`,"planet.gasriese":`Gasriese`,"planet.entdeckt":`entdeckt {jahr}`,"planet.bahn":`Bahn`,"planet.halbachse":`Große Halbachse`,"einheit.jahre":`Jahre`,"planet.fastKreis":`fast Kreis`,"planet.abstandErde":`Abstand zur Erde`,"planet.koerper":`Körper`,"planet.radius":`Radius`,"planet.erdradien":`Erdradien`,"planet.masse":`Masse`,"planet.erdmassen":`Erdmassen`,"planet.temperatur":`Gleichgewichts-Temperatur`,"planet.dichte":`Dichte (grob)`,"planet.hinweis":`Werte aus dem NASA Exoplanet Archive (Tabelle „pscomppars“: beste kombinierte Werte). Die Gleichgewichts-Temperatur gilt ohne Atmosphäre – die echte Oberfläche kann deutlich wärmer sein. Die Bahn in der 3D-Ansicht ist schematisch (stark vergrößert, Lage im Raum unbekannt).`,"arm.Per":`Perseus-Arm`,"arm.Loc":`Lokaler Arm (Orion-Arm)`,"arm.LoS":`Ausläufer des Lokalen Arms`,"arm.SgN":`Sagittarius-Carina-Arm (nahe Seite)`,"arm.SgF":`Sagittarius-Carina-Arm (ferne Seite)`,"arm.ScN":`Scutum-Centaurus-Arm (nahe Seite)`,"arm.ScF":`Scutum-Centaurus-Arm (ferne Seite)`,"arm.Nor":`Norma-Arm`,"arm.Out":`Äußerer Arm`,"arm.OSC":`Äußerer Scutum-Centaurus-Arm`,"arm.3kN":`3-kpc-Arm (nahe Seite)`,"arm.3kF":`3-kpc-Arm (ferne Seite)`,"arm.CtN":`Centaurus-Arm`,"arm.AqS":`Aquila-Ausläufer`,"arm.CrN":`Crux-Arm`,"arm.Con":`Verbindungsarm`,"arm.GC":`Galaktisches Zentrum`,"objekt.offenerHaufen":`Offener Sternhaufen`,"objekt.bewegungsgruppe":`Bewegungsgruppe`,"objekt.kugelsternhaufen":`Kugelsternhaufen`,"objekt.sternhaufen":`Sternhaufen`,"objekt.maser":`Maser (Spiralarm-Messpunkt)`,"objekt.pulsar":`Pulsar`,"objekt.planetensystem":`Planetensystem`,"objekt.sternhaufenText":`Sterne, die gemeinsam aus derselben Gaswolke entstanden sind und sich zusammen bewegen. Gaia hat tausende neue gefunden.`,"objekt.kugelText":`Uralte, kugelförmige Haufen aus 100 000 bis Millionen Sternen, meist im Halo der Milchstraße – fast so alt wie das Universum.`,"objekt.maserText":`Natürliche „Mikrowellen-Laser“ in Sternentstehungsgebieten. Ihre Parallaxe wird mit Radioteleskopen extrem genau gemessen – so wurden die Spiralarme vermessen.`,"objekt.pulsarText":`Schnell rotierender Neutronenstern (Rest einer Supernova), der wie ein Leuchtturm Radiopulse aussendet. Entfernung meist aus der Dispersion geschätzt.`,"objekt.planetensystemText":`Stern mit bestätigten Exoplaneten (NASA Exoplanet Archive).`,"objekt.abstandZentrum":`Abstand zum Zentrum`,"objekt.hoehe":`Höhe über der Ebene`,"objekt.mitglieder":`Mitglieder (Gaia)`,"objekt.alter":`Alter`,"objekt.mrdJahre":`Mrd. Jahre`,"objekt.mioJahre":`Mio. Jahre`,"objekt.radius50":`Radius (Hälfte der Sterne)`,"objekt.qualitaet":`Qualität (CST)`,"objekt.zuverlaessig":`zuverlässig`,"objekt.unsicher":`unsicher`,"objekt.metall":`Metallgehalt [Fe/H]`,"objekt.metallarm":`sehr metallarm (alt)`,"objekt.spiralarm":`Spiralarm`,"objekt.parallaxeFehler":`Parallaxe-Fehler`,"objekt.rotation":`Rotationsperiode`,"objekt.proSekunde":`ms · {n}× pro Sekunde`,"objekt.sekunden":`Sekunden`,"objekt.art":`Art`,"objekt.planeten":`Planeten`,"objekt.hinfliegen":`hinfliegen`,"objekt.daten":`Daten`,"vorlage.alles":`Alles`,"vorlage.zwillinge":`Sonnen-Zwillinge`,"vorlage.riesen":`Rote Riesen`,"vorlage.zwerge":`Weiße Zwerge`,"vorlage.schnell":`Schnellläufer > 150 km/s`,"vorlage.scheibe":`Dünne Scheibe |z| < 300 pc`,"vorlage.kpc":`Innerhalb 1 kpc`,"vorlage.auffaellige":`Nur Auffällige`,"galaxis.demoLeer":`Demo leer → Reiter „Daten“`,"galaxis.katalogLeer":`Gaia-Katalog leer → Reiter „Daten“`,"galaxis.serverWeg":`Server nicht erreichbar – versuche es weiter ({fehler})`,"galaxis.serverDa":`Server wieder erreichbar.`,"galaxis.demoErzeugt":`Demo-Galaxis erzeugt.`,"galaxis.neueSterne":`{n} neue Sterne geladen – Karte aktualisiert.`,"galaxis.schichtZeile":`{n} Sterne · {mb} · Entfernung: {quelle}`,"galaxis.ausgewertet":`{n} Sterne ausgewertet (mit WISE-Infrarot)`,"galaxis.detektorFehler":`Bei der letzten Auswertung abgebrochen: {namen} – deren Trefferzahl ist nicht aussagekräftig (Details im Server-Protokoll).`,"galaxis.zufallErwartet":`Durch Zufall/Messfehler zu erwarten:`,"galaxis.hintergrundZeile":`↳ dazu {erwartet} ± {fehler} durch Galaxien, die zufällig hinter einem Stern liegen`,"galaxis.zufallZeile":`{titel} ~{erwartet} von {treffer}`,"galaxis.unzuverlaessig":`{n} unzuverlässige Messungen ausgeklammert`,"galaxis.ohneVertrauenswert":`Sterne mit unzuverlässiger Astrometrie sind schon beim Laden aussortiert`,"galaxis.ungeprueft":`, {n} noch ungeprüft`,"galaxis.zwischenstand":`Zwischenstand`,"galaxis.nichtAusgewertet":`<span style="color:var(--gelb)">noch nicht ausgewertet</span> – Sterne haben noch keine Markierungen.`,"galaxis.wirdAngehalten":`Wird angehalten …`,"galaxis.anhalten":`Anhalten`,"galaxis.fortsetzen":`{quelle} fortsetzen`,"galaxis.laden":`{quelle} Stufe S laden`,"galaxis.ansichtTitel":`Ansicht mit dem aktuellen Stand neu laden`,"galaxis.ansicht":`↻ Ansicht`,"galaxis.auswertenTitel":`Detektoren (IR, RUWE, Geschwindigkeit, HR) jetzt über alle geladenen Sterne laufen lassen`,"galaxis.auswerten":`Auswerten`,"galaxis.restzeit":`noch ca. {dauer}`,"galaxis.pausiert":`⏸ Pausiert:`,"galaxis.anonym":`Tipp: Mit einem kostenlosen ESA-Konto (oben „Anmelden“) lädt es schneller.`,"galaxis.erzeugeDemo":`Erzeuge Demo …`,"galaxis.demoNeu":`Demo neu erzeugen`,"galaxis.demoErzeugen":`Demo-Galaxis erzeugen`,"galaxis.demoText":`Künstliche Milchstraße (Scheibe, Spiralarme, Balken), „beobachtet“ wie von Gaia: mit Helligkeitsgrenze und Staub. Die Objekte (Sternhaufen, Pulsare …) sind trotzdem echt.`,"galaxis.werteAus":`Werte aus …`,"galaxis.ausgewertetMeldung":`Detektoren ausgewertet – Markierungen aktualisiert.`,"galaxis.auswertungFehler":`Auswertung: {fehler}`,"galaxis.katalogeFehlen":`Nicht alle Kataloge erreichbar: {liste}`,"galaxis.objekteFehler":`Objekte nicht ladbar: {fehler}`,"galaxis.nichtErreichbar":`nicht erreichbar`,"galaxis.farbeArm":`Farbe = Spiralarm`,"galaxis.ladeSterne":`lade Sterne …`,"galaxis.sterneFehler":`Sterne nicht ladbar: {fehler}`,"galaxis.passen":`<b>{n}</b> Sterne passen zum Filter.`,"galaxis.stichprobe":`Gezeigt: gleichmäßige Stichprobe von {n}`,"galaxis.alleGezeigt":`Alle {n} werden gezeigt`,"galaxis.nachgeladen":`+ <b>{n}</b> beim Hineinzoomen nachgeladen.`,"galaxis.mehrBeimZoomen":`– beim Hineinzoomen werden mehr nachgeladen.`,"galaxis.plaketteSterne":`<b>{n}</b> Sterne`,"galaxis.plaketteStichprobe":`<b>{n}</b> von {gesamt} Sternen <span title="Gleichmäßige Stichprobe – beim Hineinzoomen werden weitere nachgeladen">(Stichprobe)</span>`,"galaxis.plaketteObjekte":`<b>{n}</b> Objekte`,"galaxis.nachladenFehler":`Nachladen fehlgeschlagen: {fehler}`,"galaxis.katalogLeerMeldung":`Der Katalog ist noch leer – erst im Reiter „Daten“ laden.`,"galaxis.filterAngewendet":`Filter angewendet: {n} Sterne passen.`,"galaxis.gefunden":`Gefunden: {name}`,"galaxis.positionVon":`Position von {name}`,"galaxis.nichtsGefunden":`Nichts gefunden.`,"galaxis.exportLaeuft":`Export wird erstellt …`,"galaxis.exportAbgeschnitten":`Export enthält nur die {n} nächsten von {gesamt} passenden Sternen – für alle den Filter enger stellen.`,"galaxis.exportFertig":`Export: {n} Sterne.`,"galaxis.exportFehler":`Export fehlgeschlagen: {fehler}`,"pruefui.ladeFehler":`Prüfliste nicht ladbar: {fehler}`,"pruefui.artefakt":`Artefakt`,"pruefui.natuerlich":`Natürlich`,"pruefui.ungeklaert":`Ungeklärt`,"pruefui.ungeprueft":`Ungeprüft`,"pruefui.inListe":`{n} Kandidaten in der Liste. Automatische Einschätzung ≠ Entscheidung – den Status setzt du.`,"pruefui.ausgeblendet":`({n} aus anderer Herkunft ausgeblendet – siehe „Herkunft“)`,"pruefui.ungeprueftKlein":`ungeprüft`,"pruefui.leer":`Noch keine Kandidaten. Treffer über die Infotafel oder „IR übernehmen“ hinzufügen.`,"pruefui.keineIr":`In der aktuellen Ansicht gibt es keine Infrarot-Treffer.`,"pruefui.nichts":`Nichts zu prüfen.`,"pruefui.nichtGestartet":`Prüfung nicht gestartet: {fehler}`,"pruefui.titel":`Prüfung`,"pruefui.hinzu":`Zur Prüfliste hinzufügen`,"pruefui.ausschlaggebend":`Ausschlaggebend: {liste}`,"pruefui.nochNicht":`Noch nicht geprüft`,"pruefui.entscheidung":`Deine Entscheidung`,"pruefui.notiz":`Notiz`,"pruefui.notizBeispiel":`z. B. In ESASky W3/W4 angesehen: Nachbar 8″ entfernt …`,"pruefui.neuPruefen":`Neu prüfen`,"pruefui.jetztPruefen":`Jetzt prüfen`,"pruefui.entfernen":`Aus Liste entfernen`,"pruefui.geprueftAm":`Geprüft: {zeit}`,"anm.angemeldet":`Angemeldet`,"anm.angemeldetAls":`<span style="color:var(--gruen)">✓ Angemeldet als <b>{benutzer}</b></span> – Abfragen nutzen deine eigene Warteschlange.`,"anm.gespeichert":`Zugangsdaten gespeichert – Anmeldung erfolgt bei der nächsten Abfrage.`,"anm.anonym":`Zurzeit <b>anonym</b> (gemeinsame Warteschlange).`,"anm.pruefe":`Prüfe beim ESA-Archiv …`,"anm.angemeldetPunkt":`Angemeldet.`,"anm.abgemeldet":`Abgemeldet – Zugangsdaten gelöscht.`,"eigenschaft.entfernung":`Entfernung`,"eigenschaft.tempo":`Geschwindigkeit`,"eigenschaft.leuchtkraft":`Absolute Helligkeit M_G (kleiner = leuchtstärker)`,"eigenschaft.farbe":`Farbe BP−RP`,"eigenschaft.infrarot":`Infrarot-Farbe W1−W3`,"eigenschaft.hoehe":`Höhe über der Milchstraßen-Ebene`,"eigenschaft.ruwe":`RUWE (Wackeln)`,"treffer.gaiaBahnKurz":`Bahn gemessen`,"treffer.gaiaBahn":`Gaia DR4 hat die Bewegung um einen Begleiter selbst bestimmt – stärkerer Hinweis als RUWE`,"licht.titel":`Lichtkurve`,"licht.einleitung":`Wird der Stern zwischendurch dunkler? Einzelmessungen aus Gaia DR4 (2014–2020).`,"licht.laden":`Lichtkurve laden`,"licht.neu":`Neu laden`,"licht.laedt":`Lädt aus dem Gaia-Archiv … das kann eine Minute dauern.`,"licht.dips":`{n} bestätigte Einbrüche, der tiefste um {t} %`,"licht.dipEiner":`1 bestätigter Einbruch um {t} %`,"licht.einzelne":`Kein bestätigter Einbruch. Auffällige Messungen in G: {n}, davon {w} durch die Farbkanäle BP/RP widerlegt (Messeffekt)`,"licht.schwankt":`Dauernd veränderlich (±{s} %), überwiegend nach unten – typisch für ein enges Doppelsternpaar`,"licht.ruhig":`Kein Einbruch in {n} Messungen`,"licht.zu_wenig":`Nur {n} brauchbare Messungen – zu wenig für eine Aussage`,"licht.kein_partner":`Zu diesem Stern gibt es keinen eindeutigen Partner in DR4.`,"licht.natuerlich":`Natürliche Erklärung: meistens ein Begleiter, der vor dem Stern vorbeizieht, oder Staub.`,"licht.gegenprobe":`Gegenprobe: {n} ebenso starke bestätigte Aufhellungen`,"licht.grenze":`{n} Messungen an {t} Tagen, Streuung {s} %. Dazwischen liegen oft Wochen – kurze Einbrüche verpasst Gaia meistens.`,"licht.dipZeile":`{j}: −{t} % ({s} σ)`,"licht.achse":`Helligkeit gegenüber dem Median, {a} bis {b}`,"bahn.titel":`Bahn in der Milchstraße`,"bahn.einleitung":`Genaue Bahn über ±500 Mio. Jahre, numerisch berechnet mit <b>galpy</b> im Massenmodell der Milchstraße von McMillan (2017) – Scheiben, Bulge, Gas und dunkle Materie.`,"bahn.berechnen":`Bahn berechnen`,"bahn.rechnet":`berechne Bahn … {s} s`,"bahn.ohneC":`(auf diesem Rechner ohne galpys C-Teil: ~10–20 s)`,"bahn.fehler":`Bahnberechnung fehlgeschlagen`,"bahn.neuZeigen":`Bahn neu zeigen`,"bahn.duenneScheibe":`Dünne Scheibe`,"bahn.dickeScheibe":`Dicke Scheibe`,"bahn.halo":`Halo`,"bahn.hercules":`Hercules-Strom`,"bahn.ohneRvEinordnung":`Einordnung nur mit Radialgeschwindigkeit möglich (volle 3D-Bewegung nötig).`,"bahn.peri":`Nächster Punkt zum Zentrum`,"bahn.apo":`Fernster Punkt`,"bahn.zmax":`Max. Höhe über der Ebene`,"bahn.zugehoerigkeit":`Zugehörigkeit (Bensby et al. 2014)`,"bahn.ohneRv":`<b>Radialgeschwindigkeit unbekannt</b> – als 0 angenommen. Die Bahn ist darum nur eine Möglichkeit, nicht gemessen.`,"bahn.legende":`In der Karte: blau = Vergangenheit, orange = Zukunft. Auf der kosmischen Zeitachse markiert ein weißer Punkt die genaue Position zur gewählten Zeit (die Sterne selbst laufen auf der schnellen Näherung). Modell {modell} (R₀ = {r0} kpc, v₀ = {v0} km/s) · Rechenzeit {s} s.`,"karte.schema":`Schema der Milchstraße · Modell, keine Messung`,"karte.sgra":`Sgr A* · Schwarzes Loch im Zentrum`,"karte.zentrum":`→ Milchstraßen­zentrum  l = 0°`,"karte.drehrichtung":`Drehrichtung  l = 90°`,"karte.antizentrum":`Antizentrum  l = 180°`,"karte.nordpol":`galaktischer Nordpol ↑`,"karte.planetenSchema":`Bahnen schematisch, nicht maßstabsgetreu`,"mb.titel":`Mitbeweger`,"mb.einleitung":`Sterne in der Nähe, die sich gleich schnell in dieselbe Richtung bewegen – Hinweis auf eine gemeinsame Herkunft.`,"mb.umkreis":`Umkreis (pc)`,"mb.dv":`Tempo-Unterschied bis (km/s)`,"mb.finden":`Mitbeweger finden`,"mb.sucht":`suche …`,"mb.anzahl":`{n} Mitbeweger`,"mb.zufall":`Zufall: ~{n}`,"mb.sicher":`{sicher} mit voller 3D-Geschwindigkeit bestätigt, {kandidaten} Kandidaten (Radialgeschwindigkeit fehlt). Geprüft: {geprueft} Sterne im Umkreis.`,"mb.gebunden":`<b>{n} davon vermutlich gravitativ gebunden</b> – ein weiter Doppel- oder Mehrfachstern: gleiche Entfernung, und der Tempo-Unterschied ist kleiner als die Fluchtgeschwindigkeit (Masse grob aus der Helligkeit: {m} Sonnenmassen). Die übrigen haben nur eine gemeinsame Herkunft.`,"mb.niemand":`Niemand bewegt sich mit – vermutlich ein Einzelgänger (oder der Katalog ist hier noch lückenhaft).`,"mb.deutlich":`Deutlich mehr als durch Zufall zu erwarten: Das spricht für eine echte Gruppe (z. B. Sternhaufen oder Doppelstern).`,"mb.kaum":`Kaum mehr als durch Zufall zu erwarten – nicht überbewerten.`,"mb.entfernt":`{n} pc entfernt`,"mb.bestaetigt":`3D bestätigt`,"mb.kandidat":`Kandidat`,"mb.gebundenKurz":`gebunden`,"mb.gezeigt":`Gezeigt: die {n} nächsten in der Liste; alle {alle} in der Karte.`,"mb.monteCarlo":`<b>Messfehler berücksichtigt:</b> {n} von {alle} bewegen sich mit mindestens 90 % Wahrscheinlichkeit mit ({z} Ziehungen innerhalb der Gaia-Fehler, inkl. Kopplung von Parallaxe und Eigenbewegung).`,"mb.prozent":`{p} %`,"bahn.faecherRechnet":`berechne den Bahnfächer aus den Messfehlern …`,"bahn.faecher":`In Klammern: Spannweite aus {n} möglichen Bahnen innerhalb der Messfehler (16.–84. Perzentil, ≈ ±1σ). In der Karte als blasser Fächer.`,"bahn.ohneFehler":`Für diesen Stern sind die Messfehler noch nicht geladen – darum nur eine Bahn ohne Spannweite.`,"guete.titel":`Wie gut sind die Detektoren?`,"guete.einleitung":`Gemessen, nicht behauptet: Künstliche Auffälligkeiten bekannter Stärke wurden in echte Sterne eingebaut (Injection-Recovery), bekannte Objekte aus der Fachliteratur geprüft und die Gruppensuche um alle bekannten Haufen laufen gelassen.`,"guete.stichprobe":`Stichprobe: {n} echte Sterne, {k} Testfälle je Stärke.`,"guete.zeile":`Grundrate {grund} % · 50 % wiedergefunden ab {schwelle}`,"guete.nieErreicht":`nie (bis zur stärksten Testgröße)`,"guete.karte":`Empfindlichkeitskarte bei {s} {e}: Anteil gefunden je Entfernung × Sterntyp (%)`,"guete.testfaelle":`Testfälle`,"guete.gold":`Goldstandard (bekannte Objekte aus der Literatur)`,"guete.goldZeile":`{gefunden} von {geprueft} gefunden · {fehl} Fehlalarme bei {gegen} Gegenproben`,"guete.pma":`Hipparcos–Gaia-Bewegungsanomalie (Kervella et al. 2022): {auch} von {geprueft} auch von RUWE gemeldet ({q}) – Überschneidung, kein Ziel von 100 %: die Anomalie sieht weite Bahnen über 25 Jahre, RUWE enge`,"guete.bahnenEigene":`Gaias eigene Doppelstern-Bahnen: {gefunden} von {geprueft} werden gemeldet ({q}). Kein unabhängiger Test – der Detektor übernimmt diese Lösungen direkt; {ueber} weitere leuchten sichtbar mit und werden bewusst nicht gemeldet.`,"guete.bahnen":`Gaia-Bahnlösungen (Wackeln nachgewiesen): {gefunden} von {geprueft} gemeldet ({q}); {ueber} weitere stehen über der Hauptreihe (heller Begleiter, bewusst nicht gemeldet)`,"guete.gruppen":`Gruppensuche gegen Hunt & Reffert (2023)`,"guete.gruppenZeile":`{gefunden} von {n} bekannten Haufen wiedergefunden (bis 250 pc, Himmelsgegend vollständig geladen). Nach Entfernung:`,"statisch.nurLokal":`In der Online-Demo nicht verfügbar – dafür braucht es den Python-Server. Das Programm lokal starten (Anleitung im README), dann geht alles.`,"statisch.nichtInAuswahl":`Dieser Stern ist nicht in der Auswahl der Online-Demo (lokal sind alle geladenen Sterne verfügbar).`,"statisch.sucheLeer":`Bitte eine Gaia-Nummer oder einen Objektnamen eingeben.`,"statisch.sucheOffline":`„{q}“ ist kein Objekt der eingebauten Kataloge. Die freie Namenssuche über SIMBAD braucht den Server (lokal starten).`,"statisch.keineLiveDaten":`Online-Demo: Live-Daten aus dem Gaia-Archiv und SIMBAD gibt es nur in der lokalen Version.`,"allgemein.erklaerung":`Erklärung anzeigen`,"galaxis.kachelnKurz":`{n}/{gesamt}`,"galaxis.markierungenKurz":`<b>{n}</b> auffällige Sterne markiert`,"galaxis.zwischenstandInfo":`Noch nicht alle Himmelskacheln geladen – die Schwellen der Detektoren können sich mit mehr Sternen noch leicht verschieben.`,"galaxis.details":`Details zur Auswertung`,"zeit.grafikFehlt":`Die kosmische Zeitachse braucht eine Grafikkarte, die in 32-Bit-Texturen rechnen kann.`,"zeit.feldFehlt":`Kraftfeld der Milchstraße konnte nicht geladen werden: {fehler}`,"zeit.hinweisKosmischKurz":`Sterne um die heutige Sonne – mehr …`,"statisch.titel":`Online-Demo`,"statisch.hinweis":`{n} echte Gaia-Sterne`,"statisch.grundlage":`Grundlage: <b>{n}</b> Sterne, <b>{m}</b> davon auffällig`,"statisch.karte":`{n} echte Gaia-Sterne, Stand {datum}. Filter, Bahnen, Gruppensuche und Prüfung gibt es in der lokalen Version.`,"statisch.schliessen":`Hinweis schließen`,"statisch.lokal":`Lokal installieren`,"gr.titel":`Gruppen in der Umgebung finden`,"gr.einleitung":`Sucht ohne Vorwissen nach Sternhaufen und Bewegungsgruppen: Sterne, die nah beieinander stehen <b>und</b> sich gleich bewegen (HDBSCAN, dann Konvergenzpunkt-Methode für perspektivisch richtige Mitglieder). Funde werden mit dem Haufenkatalog von Hunt &amp; Reffert (2023) verglichen.`,"gr.umkreis":`Umkreis (pc)`,"gr.finden":`Gruppen finden`,"gr.rechnet":`suche Gruppen … {s} s`,"gr.fehler":`Gruppensuche fehlgeschlagen`,"gr.anzahl":`{n} Gruppen`,"gr.zufall":`Kontrollprobe: {n}`,"gr.zusammenfassung":`Geprüft: {geprueft} genau gemessene Sterne im Umkreis von {r} pc. {verworfen} weitere Kandidaten ohne ausreichende Signifikanz verworfen.`,"gr.verkleinert":`Zu viele Sterne – gesucht wurde nur in den nächsten {r} pc.`,"gr.keine":`Keine signifikante Gruppe gefunden.`,"gr.zufallHinweis":`In der Kontrollprobe mit vertauschten Bewegungen kamen {n} Gruppen durch – mit so vielen Zufallstreffern ist hier zu rechnen.`,"gr.zufallNull":`Kontrollprobe mit vertauschten Bewegungen: keine Zufallsgruppe – die Funde sind echte Häufungen in Ort und Bewegung.`,"gr.bekannt":`bekannt: {name}`,"gr.unbekannt":`nicht im Katalog`,"gr.unbekanntHinweis":`„Nicht im Katalog“ heißt noch nicht „neu entdeckt“: Es kann der Ausläufer eines bekannten Haufens sein, ein Teil einer großen Assoziation oder eine Gruppe aus neueren Arbeiten. Prüfen: Liegen die Mitglieder im HR-Diagramm auf einer gemeinsamen Alterslinie? Was sagen SIMBAD und VizieR zu dieser Gegend?`,"gr.zeile":`{n} Sterne ({sicher} sicher) · {d} pc · r50 {r} pc · Streuung {s} km/s · Signifikanz {sig} σ · Kontrast {k}×`,"gr.raum":`Gemeinsame Raumbewegung (U, V, W): {u}, {v}, {w} km/s`,"gr.alle":`Alle Gruppen markieren`,"gr.legende":`Klick auf eine Gruppe: Mitglieder in Karte und HR-Diagramm hervorheben. Signifikanz = Cluster-Signifikanztest von Hunt & Reffert (2021): Stehen die Mitglieder signifikant dichter als die Feldsterne daneben? Gezeigt ab 3σ. „Sicher“ = Mitglieder mit mindestens 50 % Wahrscheinlichkeit nach der Methode von Sanders (1971). Kontrast = so viel mal mehr Sterne mit dieser Bewegung, als bei der Sterndichte dort zufällig zu erwarten wären. Rechenzeit {s} s.`,"lasso.titel":`Lasso-Auswahl`,"lasso.sterne":`{n} Sterne`,"lasso.kegel":`Das Lasso umfasst <b>alle Entfernungen hinter der Umrandung</b> (einen Kegel). Drehe die Karte, um zu sehen, ob die Sterne auch in der Tiefe zusammengehören – im HR-Diagramm sind sie hervorgehoben.`,"lasso.distMedian":`Entfernung (Median)`,"lasso.spanne":`Spanne`,"lasso.tempoMedian":`Tempo (Median)`,"lasso.mitRv":`mit Radialgeschw.`,"lasso.auffaellig":`Auffälligkeiten in der Auswahl`,"lasso.csv":`Auswahl als CSV speichern`,"lasso.pruefliste":`Auffällige in die Prüfliste ({n})`},ou={"kopf.keinDatensatz":`no dataset loaded`,"kopf.epoche":`Epoch`,"kopf.suche":`Object / Gaia ID`,"kopf.exportTitel":`All results + metadata as ZIP`,"kopf.export":`Export`,"kopf.anmeldenTitel":`Log in to the Gaia archive (own job queue)`,"kopf.anmelden":`Log in`,"kopf.spracheTitel":`Auf Deutsch umschalten`,"kopf.spracheKnopf":`DE`,"kopf.hilfeTitel":`Help (H)`,"reiter.g-daten":`Data`,"reiter.g-filter":`Filter`,"reiter.ebenen":`Layers`,"reiter.pruefung":`Vetting`,"reiter.argus":`Argus`,"argus.titel":`Argus`,"argus.frage":`Question for Argus`,"argus.meldungen":`reports`,"argus.staub":`Dust`,"argus.staubInfo":`Is the star brighter at 12 or 22 µm (W3, W4) than its other measurements suggest? Usually the cause is warm dust, a background galaxy or an image artefact.`,"argus.infrarot":`Near infrared`,"argus.infrarotInfo":`Do J, H, Ks, W1 and W2 match the visible light? Both too bright and too faint are reported. Common causes are cool companions, young stars and blended neighbours.`,"argus.licht":`Visible light`,"argus.lichtInfo":`Do colour, colour quality and absolute magnitude match the other values?`,"argus.lichtGrenze":`Argus recognises unusual colours well. Whether a star is too faint or too bright for its colour is judged only unreliably.`,"argus.bewegung":`Motion`,"argus.bewegungInfo":`Do speed, RUWE and the noise of the position measurement fit the star? High values often hint at a companion, high speed at a halo star.`,"argus.seltenheit":`Rare type`,"argus.seltenheitInfo":`How isolated is the star on the inner star map of Argus, compared with equally well measured stars? Rare types such as cataclysmic variables rank high. There is no single conspicuous value here.`,"argus.inKarte":`Show all reports on the map`,"argus.rangliste":`Ranking`,"argus.passend":`{n} of {alle}`,"argus.nurNeue":`Only what no detector reports`,"argus.nurHeller":`Only what is brighter than expected`,"argus.zahlInfo":`How many of the first 3,000 ranks match the settings`,"argus.ohneStoerung":`Without possible image artefacts`,"argus.hervor":`Highlight list on the map`,"argus.hervorgehoben":`{n} stars of the list highlighted.`,"argus.laedt":`loading ranking …`,"argus.leer":`No star matches these settings.`,"argus.guete":`How good is Argus?`,"argus.gueteText":`Artificial anomalies found, tested on {n} stars Argus never learned from (dimming: 20,000 other stars).`,"argus.gStaub":`W3 and W4 brighter by 0.5 / 1 / 2 mag`,"argus.gWise":`all WISE bands brighter by 0.2 / 0.5 mag`,"argus.gVertauscht":`one value swapped`,"argus.gDunkel":`dimmed by 0.2 / 0.5 / 1 mag`,"argus.gScheiben":`{n} real debris discs (1 = perfect, 0.5 = chance)`,"argus.gMelde":`reported stars, four questions`,"argus.gueteHinweis":`Reported stars include real anomalies, measurement errors and image artefacts. Argus does not tell them apart.`,"argus.wasFrage":`How does Argus work?`,"argus.wasText":`Argus is a small neural network trained only on the stars of this catalogue. It hides one measurement, predicts it from the others and compares. Per question it reports about one in 1,000 stars. Every star is judged by two networks that never saw it during training.`,"argus.fehlt":`The Argus data package is not installed. The rest of the app works without restriction.`,"argus.prueft":`Argus is checking …`,"argus.gemeldet":`reported by Argus`,"argus.keineMeldung":`Argus finds nothing conspicuous here. That does not mean the star is ordinary.`,"argus.nichtBeurteilbar":`Cannot be judged.`,"argus.nichtBeurteilbarKurz":`cannot be judged`,"argus.grundDemo":`This star is synthetic. Argus only judges real stars.`,"argus.grundWeit":`Argus only knows stars within 250 pc.`,"argus.grundPaket":`The data package contains no verdict for this star.`,"argus.grundFarbe":`The colour BP−RP is missing.`,"argus.grundInfrarot":`Fewer than three infrared values are measured.`,"argus.grundBegleit":`The observing conditions lie outside what Argus has learned.`,"argus.grundW3":`W3 and W4 are not measured.`,"argus.grundMesslage":`Too few similarly measured stars for comparison.`,"argus.platz":`rank {n}`,"argus.als":`{p} %`,"argus.auffaelligAls":`More conspicuous than {p} % of the comparison stars.`,"argus.balkenInfo":`Percentage of comparison stars that are less conspicuous. The middle of the bar is the reporting limit (99.9 %).`,"argus.begruendung":`{name} = {gemessen}, expected {erwartet} ({von} to {bis}): {abweichung}`,"argus.heller":`{d} brighter`,"argus.schwaecher":`{d} fainter`,"argus.roeter":`{d} redder`,"argus.blauer":`{d} bluer`,"argus.hoeher":`{d} higher`,"argus.niedriger":`{d} lower`,"argus.seltenText":`Only few stars measured under similar conditions are this isolated on the inner map.`,"argus.vorsicht":`Caution:`,"argus.stoerKurz":`check image`,"argus.stoerAusgedehnt":`The infrared source is extended, possibly a nebula or a galaxy.`,"argus.stoerNachbar":`A second infrared source lies within 15 arcseconds.`,"argus.stoerWise":`WISE flags a possible image artefact in W3 or W4.`,"argus.auch":`Also reported by: {namen}.`,"argus.andererGrund":`A classical detector reports this star for a different reason.`,"argus.nurArgus":`No classical detector reports this star.`,"argus.nurDetektor":`Reported only by the classical detector: {namen}.`,"argus.uebrige":`Other questions`,"argus.alleFragen":`All five questions`,"argus.aehnliche":`Find similar stars`,"argus.vergleicht":`comparing all stars …`,"argus.aehnlicheText":`The {n} most similar of {alle} stars, closest first. Argus also reports {auch} of them.`,"argus.ebene":`Argus`,"argus.ebeneInfo":`Stars Argus reports for at least one question. If a star already has a detector ring, that colour stays.`,"argus.kAbsG":`M_G`,"argus.kRauschen":`noise`,"argus.kTempo":`speed`,"argus.kFarbguete":`quality`,"argus.demoListe":`The ranking shows real stars. Switch to Gaia DR4 in the Data tab to open them.`,"argus.mAbsG":`absolute magnitude`,"argus.mRauschen":`position noise`,"argus.mTempo":`transverse speed`,"argus.mFarbguete":`colour quality C*`,"daten.quelle":`Source`,"daten.dr4Info":`real measurements`,"daten.demoInfo":`synthetic`,"daten.katalog":`Catalogue`,"daten.stufeFrage":`What are the three layers?`,"daten.stufeText":`<b>Solar neighbourhood:</b> all precisely measured stars within 250 pc, with infrared – the detectors run here.<br><b>Bright stars:</b> brighter than G&nbsp;=&nbsp;9 over the whole sky.<br><b>Random sample:</b> across the whole Galaxy.<br>Each layer is loaded in 192 sky tiles; you can stop any time, loaded tiles are kept.`,"filter.vorlagen":`Presets`,"filter.schichten":`Layers`,"filter.bereiche":`Ranges`,"filter.leerEgal":`empty = any`,"filter.treffer":`Detector hits`,"filter.entfernung":`Distance`,"filter.entf_alle":`all distances`,"filter.entf_parallaxe":`measured only (parallax)`,"filter.entf_bailer_jones":`estimated only (Bailer-Jones)`,"filter.nurRv":`Only with radial velocity`,"filter.anwenden":`Apply`,"filter.zuruecksetzen":`Reset`,"filter.export":`Export filtered stars`,"ebenen.bezug":`Reference point`,"ebenen.sonne":`Sun`,"ebenen.objekte":`Objects`,"ebenen.echteKataloge":`real catalogues`,"ebenen.ladeKataloge":`loading catalogues …`,"ebenen.schema":`Milky Way schematic (model)`,"ebenen.detektoren":`Detectors`,"ebenen.nurMarkierte":`Show marked stars only`,"ebenen.einfaerben":`Colour by`,"ebenen.farbeZeigt":`Colour shows`,"ebenen.groesseZeigt":`Size shows`,"ebenen.darstellung":`Display`,"ebenen.helligkeitTitel":`Correction to the automatic exposure (as on a camera): brighter to the right – e.g. to make the disc visible in the full-Galaxy view`,"ebenen.helligkeit":`Brightness`,"ebenen.sterngroesse":`Star size`,"ebenen.leuchten":`Glow`,"ebenen.milchstrasse":`Milky Way`,"ebenen.ringe":`Distance rings`,"ebenen.drehen":`Auto-rotate`,"ebenen.unzuverlTitel":`Hide stars with implausible measurements (grey) completely`,"ebenen.unzuverl":`Hide unreliable measurements`,"pruef.liste":`Vetting list`,"pruef.uebernehmenTitel":`Add all infrared hits of the current view to the vetting list`,"pruef.uebernehmen":`Add IR hits`,"pruef.pruefenTitel":`Automatically vet all candidates not yet checked`,"pruef.pruefen":`Vet`,"pruef.kandidaten":`Candidates`,"pruef.herkunftTitel":`Which candidates are shown: demo candidates are not part of real Gaia data`,"pruef.herkunft_ansicht":`Origin: matching the view`,"pruef.herkunft_echt":`Origin: real Gaia data only`,"pruef.herkunft_demo":`Origin: demo only`,"pruef.herkunft_alle":`Origin: all`,"pruef.filter_alle":`All`,"pruef.filter_ungeprueft":`Not vetted`,"pruef.filter_u_ungeklaert":`Automatic: unexplained`,"pruef.filter_u_wahrscheinlich_artefakt":`Automatic: artefact`,"pruef.filter_u_wahrscheinlich_natuerlich":`Automatic: natural`,"pruef.filter_offen":`Status: open`,"pruef.filter_ungeklaert":`Status: unexplained`,"pruef.filter_natuerlich":`Status: naturally explained`,"pruef.filter_artefakt":`Status: artefact`,"pruef.filter_verworfen":`Status: rejected`,"pruef.csv":`Vetting list as CSV`,"pruef.wasFrage":`What is checked?`,"pruef.wasText":`Locally: position relative to the Galactic plane, evolutionary stage (main sequence/young/giant), binarity (RUWE), WISE photometric quality. In the archive (two queries for all candidates): Is the WISE source extended (galaxy)? Is the Gaia–WISE match unique? Is the W3/W4 signal strong enough? Are there bright neighbours within the WISE resolution? Does Gaia classify the source as a galaxy? Is it variable? Plus SIMBAD: is the star a known natural infrared source (young star, AGB star, Be star …)?`,"werkzeug.fokusTitel":`Magnifier: highlight stars around the pointer (key F)`,"werkzeug.fokus":`◎ Focus`,"werkzeug.lassoTitel":`Freely encircle a group of stars (key L)`,"werkzeug.linkTitel":`Copy a link to this view (key C)`,"werkzeug.link":`⧉ Link`,"werkzeug.linkKopiert":`Link to this view copied.`,"werkzeug.linkFehler":`Copying is not possible. Link: {url}`,"hud.ziel":`Target`,"hud.abstand":`Distance`,"hud.blickL":`View l`,"hud.blickB":`View b`,"hr.titel":`HR diagram`,"hr.bedienung":`Click: star · Drag: group`,"hr.aufhebenTitel":`Clear selection`,"hr.aufheben":`✕ Selection`,"hr.klappen":`Expand/collapse`,"zeit.abspielen":`Play (space)`,"zeit.titel":`Timeline`,"zeit.wertTitel":`relative to the Gaia measurement (epoch 2017.5)`,"zeit.modusTitel":`Near: straight lines, exact. Cosmic: orbits around the Galactic centre, computed for every star.`,"zeit.nah":`Near`,"zeit.kosmisch":`Cosmic`,"zeit.tempoTitel":`Speed`,"zeit.kameraTitel":`Camera while time runs: follow (star/Sun), co-rotate (anchor stays still in frame – for videos) or fixed in space`,"zeit.kamera_mitfliegen":`Follow`,"zeit.kamera_mitdrehen":`Co-rotate (video)`,"zeit.kamera_fest":`Fixed in space`,"zeit.heuteTitel":`Back to today`,"zeit.heute":`Today`,"start.titel":`Anomaly search in the Milky Way`,"start.einleitung":`A 3D map built from measurements of ESA's Gaia spacecraft. Four detectors look for anomalies: infrared excess, invisible companions, high-velocity stars and HR-diagram outliers – every hit comes with its most likely natural explanation.`,"start.galaxis":`Galaxy`,"start.galaxisInfo":`Real Gaia data (DR4), catalogues, filters`,"start.demoInfo":`synthetic galaxy, no archive needed – same features`,"start.hinweis":`A hit means “statistically unusual” – not “unexplained”.`,"anm.titel":`Archive access`,"anm.text":`With your ESA Cosmos account you get <b>your own job queue</b> instead of the shared one (which is full on release days). No account yet? <a href="https://www.cosmos.esa.int/web/gaia-users/register" target="_blank" rel="noopener">Register ↗</a>`,"anm.benutzer":`Username`,"anm.passwort":`Password`,"anm.augeTitel":`Show/hide password`,"anm.augeAria":`Show password`,"anm.los":`Log in & save`,"anm.ab":`Log out & delete credentials`,"anm.hinweis":`The app checks the credentials with the ESA archive right away and only stores them if they are correct – locally in <code>zugang_gaia.txt</code> in the project folder (plain text, as required by astroquery). Do not share or upload this file.`,"hilfe.bedienung":`Controls`,"hilfe.taste0":`<kbd>Left mouse button</kbd> drag: rotate`,"hilfe.taste1":`<kbd>Right mouse button</kbd> drag: pan`,"hilfe.taste2":`<kbd>Mouse wheel</kbd> zoom`,"hilfe.taste3":`<kbd>Click</kbd> star/object: details`,"hilfe.taste4":`<kbd>Double click</kbd> fly to star`,"hilfe.taste5":`<kbd>/</kbd> search`,"hilfe.taste6":`<kbd>Space</kbd> play timeline`,"hilfe.taste7":`<kbd>R</kbd> reset view`,"hilfe.taste8":`<kbd>F</kbd> focus magnifier on/off`,"hilfe.taste9":`<kbd>L</kbd> lasso: encircle a group`,"hilfe.taste10":`<kbd>Esc</kbd> clear selection`,"hilfe.taste11":`<kbd>C</kbd> copy link to this view`,"hilfe.sehen":`What you see`,"hilfe.sehenText":`Every point is a star at its measured position (distance from the parallax or estimated). Colour = true star colour, size = luminosity. The band in the background marks the direction of the Galactic plane (decorative, but correctly oriented). Coloured rings mark detector hits, violet rings stars with exoplanets.`,"hilfe.zeitText":`The <b>timeline</b> moves every star in a straight line along its measured velocity – a good approximation over a few 100,000 years. Without a measured radial velocity the motion along the line of sight is missing.`,"hilfe.wissenschaft":`Scientific context`,"hilfe.wissenschaftText":`A hit means “statistically unusual”, not “unexplained”. Infrared excesses almost always come from dust discs, young stars or background galaxies. Always check candidates in SIMBAD/ESASky and further catalogues.`,"hilfe.quellen":`Sources`,"zeit.hinweisNah":`{p} % of the stars: only transverse motion known`,"meldung.kandidatNichtGeladen":`This candidate is not loaded in the current view (different catalogue or filter) – showing its position.`,"legende.heiss":`hot · blue`,"legende.kuehl":`cool · red`,"legende.log":`logarithmic`,"legende.unbekannt":`dark grey = unknown · scale: 2nd–98th percentile`,"ebenen.planeten":`Stars with planets`,"ebenen.planetenInfo":`Known exoplanets from the NASA Exoplanet Archive.`,"ebenen.natuerlichMeist":`Natural explanation:`,"ebenen.mehrfach":`Multiple anomalies`,"ebenen.mehrfachInfo":`White ring: several enabled detectors at once.`,"ebenen.unzuverlaessig":`Unreliable measurement (grey)`,"ebenen.unzuverlaessigInfo":`Position probably wrong (fidelity too low). Excluded from all detectors. Can be hidden under “Display”.`,"ebenen.zahlenInfo":`Numbers = hits among the currently loaded stars. Detectors only run in the “solar neighbourhood” layer (precise distances + infrared) – Filter → “Anomalies only” shows all hits.`,"panel.stern":`Star`,"panel.ladeDetails":`loading details …`,"tooltip.planet":`{n} planet`,"tooltip.planeten":`{n} planets`,"einheit.ae":`au`,"einheit.tage":`days`,"meldung.hrBereich":`{n} stars highlighted in the HR region.`,"ebenen.sternfarbe":`Star colour (as seen by eye)`,"ebenen.groesseLeuchtkraft":`Luminosity (default)`,"ebenen.groesseGleich":`all the same size`,"meldung.lassoLeer":`No visible star inside the lasso.`,"meldung.prueflisteNeu":`{neu} added to the vetting list.`,"meldung.prueflisteNeuVorhanden":`{neu} added to the vetting list, {vorhanden} were already there.`,"zeit.tempoNah":`{n} yr/s`,"zeit.bezugNah":`relative to J2017.5`,"zeit.tempoMio":`{n} Myr/s`,"zeit.skalaMrd":`{v} Gyr`,"zeit.skalaMio":`{v} Myr`,"zeit.bezugKosmisch":`Milky Way rest frame · McMillan 2017 potential`,"zeit.genauigkeit":`Position typically known to ±{mit}, without radial velocity ±{ohne}`,"zeit.hinweisKosmisch":`Shown are the stars that are around the Sun TODAY: with slightly different orbital periods they were spread across the Galaxy in the past and will drift apart again – that is why they meet at 0. The graphics card solves the equation of motion for every star in the Milky Way mass model of McMillan (2017), the same one used by “Compute orbit”. The model is axisymmetric and constant in time (no bar or spiral arms). Stars without a measured radial velocity: motion along the line of sight as for the Sun. Objects without motion data are hidden beyond 1 Myr. The position accuracy next to the time comes from the measurement errors of real stars; the bar and spiral arms of the Milky Way are not in the model, so the true error is larger.`,"hud.sonne":`SUN`,"meldung.serverWeg":`Server not reachable: {fehler}`,"zeit.mrdJahre":`{n} Gyr`,"zeit.mioJahre":`{n} Myr`,"zeit.jahre":`{n} years`,"zeit.mrdJahreKurz":`{n} Gyr`,"zeit.mioJahreKurz":`{n} Myr`,"zeit.tagStunden":`{tage} day {h} h`,"zeit.tageStunden":`{tage} days {h} h`,"wert.zuLichtschwach":`too faint`,"wert.zuHell":`too bright`,"wert.wzBereich":`white-dwarf region`,"wert.unterHauptreihe":`below every main sequence`,"wert.extremSchnell":`extremely fast`,"wert.haloStern":`halo star`,"treffer.nachbarn":`{n} neighbours`,"treffer.irBasis":`compared via {basis}`,"treffer.aufHauptreihe":`on the main sequence`,"treffer.nichtHauptreihe":`NOT on the main sequence`,"treffer.schnell3d":`Category: {kategorie} · relative to the local standard of rest (full 3D velocity)`,"treffer.schnellQuer":`Category: {kategorie} · relative to the local standard of rest (transverse only – lower limit)`,"treffer.ruweSchwelle":`Threshold for this brightness: RUWE {s}`,"treffer.sicherheit":`Confidence {p} % (share of draws within the measurement errors in which the star stays anomalous)`,"treffer.hintergrund":`{mag} mag brighter than expected. A galaxy right behind the star could mimic this: for this one star that is unlikely ({p}), but across all tested stars about <b>{faelle} of the {treffer}</b> hits at least this strong are expected to arise this way`,"treffer.hintergrundEbene":`uncertain close to the Galactic plane: the number of sources varies strongly from place to place, and diffuse glowing dust is not included`,"treffer.unter1":`less than 1 %`,"treffer.nurProzent":`only {p} %`,"treffer.versatz":`<b>The WISE source is noticeably offset from the star</b> ({p} of equally bright stars are further off) – suggests a second source`,"treffer.photosphaereJa":`{m} mag above the stellar photosphere (colour table Pecaut & Mamajek 2013, red dwarfs: BT-Settl models) – confirmed`,"treffer.photosphaereNein":`{m} mag above the stellar photosphere (colour table Pecaut & Mamajek 2013, red dwarfs: BT-Settl models) – within the errors`,"treffer.fehlalarm":`False-alarm probability {p} % (local fdr after Efron 2004; q = {q} %)`,"treffer.pmaJa":`Hipparcos–Gaia confirms: proper-motion anomaly with S/N {snr} (Kervella et al. 2022)`,"treffer.pmaNein":`Hipparcos–Gaia: no significant proper-motion anomaly (S/N {snr}; mainly sensitive to wider orbits)`,"treffer.qGesamt":`tested across all four detectors: q = {q} (Benjamini–Hochberg)`,"treffer.pKombiniert":`several detectors combined: p = {p} (Fisher, assumes independent tests)`,"treffer.wackeln":`Wobble: {mas} mas per measurement, which is {ae} AU – the companion orbits further out than that`,"treffer.ruweHoehe":`{h} mag from the main sequence – the companion does not visibly contribute light (ordinary binaries with a bright partner sit up to 0.75 mag above it and are not reported)`,"treffer.hrVerdunkelt":`{m} mag below every main sequence allowed by age and metallicity ([M/H] ≥ {mh}, PARSEC models) – {s} σ`,"treffer.hrPaar":`Ks is {m} mag too red for this colour: very likely a <b>white dwarf with a red dwarf</b> appearing as one point`,"treffer.hrFarbeNormal":`The infrared colour is normal – no hidden red dwarf. <b>That makes this star interesting</b>`,"treffer.hrOhneKs":`Without a good Ks measurement it stays open whether a white dwarf and a red dwarf are behind this`,"treffer.hrRand":`At the edge of the diagram there are hardly any comparison stars: a rare type of star, no proof of anything unusual`,"vorbehalt.nachbar":`<b>Origin open:</b> a second star lies in the same blurry pixel`,"vorbehalt.bild":`<b>Origin open:</b> the infrared image does not match a single point – a galaxy, but also dust around the star is possible`,"vorbehalt.nachweisgrenze":`<b>Origin open:</b> without the excess WISE could not see this star. There are many stars this faint, and a galaxy happens to lie behind some of them`,"vorbehalt.fremdesLicht":`<b>Origin open:</b> the sky itself glows in this region – even stars that should be invisible`,"treffer.fremd":`Light from an unrelated source instead of the star: {p} % (measured on the 300 nearest stars that should not shine there)`,"galaxis.fremdZeile":`↳ plus about {erwartet} whose light comes from an unrelated source behind the star`,"galaxis.darunter":`including`,"art.kompakt":`possible neutron star or black hole`,"art.dunkel":`dark (usually a white dwarf)`,"art.paar":`pair of stars or dark`,"art.planet":`planets`,"art.braunerZwerg":`brown dwarfs`,"art.stern":`ordinary stars`,"art.farbeNormal":`too faint with normal colour`,"art.ohneKs":`too faint, no infrared`,"art.selten":`alone in the diagram`,"art.zwergenpaar":`white dwarf with red dwarf`,"art.rand":`rare types at the edge`,"treffer.hrDichte":`{richtung} · only {n} similar stars in the colour–magnitude diagram (dust removed)`,"treffer.hrSigma":`{richtung} for its colour`,"tess.titel":`TESS candidates`,"tess.laedt":`TESS catalogue is loading or currently unreachable – try again next time.`,"tess.demo":`Synthetic (demo)`,"tess.umlauf":`period {n} days`,"tess.erdradien":`{n} Earth radii`,"tess.abgleich":`Position match: {n}″ (Gaia position propagated back to 2000 with its proper motion)`,"panel.weisserZwerg":`White dwarf`,"panel.unzuverlaessig":`Unreliable measurement`,"panel.tessKandidat":`TESS candidate`,"panel.schliessen":`Close (Esc)`,"panel.demoStern":`Demo star (synthetic)`,"panel.idKopieren":`Copy ID`,"panel.hinfliegen":`Fly there`,"panel.auffaelligkeiten":`Anomalies`,"panel.natuerlich":`Most likely natural explanation:`,"panel.planeten":`Known planets`,"panel.nichtTrauen":`<b>This measurement cannot be trusted</b> (fidelity {v} of 1, Rybizki et al. 2022). The parallax is probably wrong – the star is likely much farther away than it appears here. It is excluded from all detectors.`,"panel.position":`Position & motion`,"panel.entfernungGeschaetzt":`Distance (estimated*)`,"panel.entfernung":`Distance`,"einheit.lj":`ly`,"panel.parallaxe":`Parallax`,"panel.lb":`Galactic l / b`,"panel.vQuer":`v transverse`,"panel.vRadial":`v radial`,"panel.rvVerworfen":`rejected`,"panel.rvVerworfenWert":`Gaia: {v} km/s · mismeasured {p} %`,"panel.unbekannt":`unknown`,"panel.auffaellig":`anomalous`,"panel.normal":`normal`,"panel.vertrauen":`Measurement fidelity`,"panel.ruweDoppelstern":`empty: Gaia solved the motion as a binary`,"panel.unzuverlaessigKurz":`unreliable`,"panel.solide":`solid`,"panel.hrAbweichung":`HR deviation`,"panel.helligkeit":`Brightness & colour`,"panel.gScheinbar":`G (apparent)`,"panel.mgAbsolut":`M_G (absolute)`,"panel.wiseQualitaet":`WISE quality`,"panel.bjHinweis":`* Parallax too imprecise for a direct distance. Statistical estimate after Bailer-Jones et al. (2021), range = 68 % interval.`,"panel.live":`Live from the archives`,"panel.liveLaedt":`querying SIMBAD and the Gaia archive …`,"panel.weiterPruefen":`Check further`,"panel.nichtErreichbar":`Not reachable: {fehler}`,"panel.simbadTyp":`SIMBAD type`,"panel.spektraltyp":`Spectral type`,"panel.simbadUnbekannt":`SIMBAD does not know this star (yet).`,"panel.parallaxeFehler":`Parallax ± error`,"panel.temperatur":`Temperature (Gaia)`,"panel.vRadialFehler":`v radial ± error`,"panel.alleSpalten":`All {n} Gaia columns`,"panel.keineBahn":`Gaia has published <b>no</b> binary orbit for this star – the high RUWE can still come from a companion (orbit too long/short or not yet processed).`,"panel.gaiaArchiv":`Gaia archive`,"panel.doppelsternBahn":`Binary orbit`,"begleiter.planet":`Companion: <b>planet</b> (below 13 Jupiter masses)`,"begleiter.brauner_zwerg":`Companion: <b>brown dwarf</b>`,"begleiter.stern":`Companion: probably a fainter star`,"begleiter.paar":`Companion is too massive and too dark for a single star: <b>close pair of stars or something dark</b>`,"begleiter.dunkel":`Companion is <b>massive but dark</b> – usually a white dwarf. A star or a pair of stars would visibly add light`,"begleiter.falsch":` (chance of error: {p} %)`,"begleiter.kompakt":`Companion heavier than any white dwarf and dark – <b>neutron star or black hole, if the orbit is right</b>. Such solutions often turn out to be wrong in follow-up observations`,"doppel.beschleunigung":`Acceleration`,"doppel.langeBahn":`Gaia only sees the motion as a curved line: one orbit takes longer than the 5½ years of observations.`,"doppel.titel":`Binary orbit (Gaia)`,"doppel.signifikanz":`significance {n}`,"doppel.umlauf":`Period`,"doppel.exzentrizitaet":`Eccentricity`,"doppel.kreis":`0 = circle`,"doppel.neigung":`Inclination`,"doppel.massenverhaeltnis":`Mass ratio`,"doppel.m1":`Mass of visible star`,"doppel.m2":`Companion mass`,"doppel.mindestmasse":`M☉ (minimum mass)`,"doppel.dunkel":`<b>Companion heavier than the visible star, but almost no light</b> – candidate for a dark companion (white dwarf, neutron star, black hole – this is how Gaia BH1 was found). Many such solutions turn out to be spurious on follow-up.`,"planet.exo":`Exoplanet`,"planet.gestein":`Rocky planet (Earth-like size)`,"planet.superErde":`Super-Earth / mini-Neptune`,"planet.neptun":`Neptune-like`,"planet.gasriese":`Gas giant`,"planet.entdeckt":`discovered {jahr}`,"planet.bahn":`Orbit`,"planet.halbachse":`Semi-major axis`,"einheit.jahre":`years`,"planet.fastKreis":`nearly circular`,"planet.abstandErde":`Distance from Earth`,"planet.koerper":`Body`,"planet.radius":`Radius`,"planet.erdradien":`Earth radii`,"planet.masse":`Mass`,"planet.erdmassen":`Earth masses`,"planet.temperatur":`Equilibrium temperature`,"planet.dichte":`Density (rough)`,"planet.hinweis":`Values from the NASA Exoplanet Archive (table “pscomppars”: best combined values). The equilibrium temperature assumes no atmosphere – the real surface can be much warmer. The orbit in the 3D view is schematic (strongly enlarged, orientation in space unknown).`,"arm.Per":`Perseus Arm`,"arm.Loc":`Local Arm (Orion Arm)`,"arm.LoS":`Local Arm spur`,"arm.SgN":`Sagittarius–Carina Arm (near side)`,"arm.SgF":`Sagittarius–Carina Arm (far side)`,"arm.ScN":`Scutum–Centaurus Arm (near side)`,"arm.ScF":`Scutum–Centaurus Arm (far side)`,"arm.Nor":`Norma Arm`,"arm.Out":`Outer Arm`,"arm.OSC":`Outer Scutum–Centaurus Arm`,"arm.3kN":`3-kpc Arm (near side)`,"arm.3kF":`3-kpc Arm (far side)`,"arm.CtN":`Centaurus Arm`,"arm.AqS":`Aquila spur`,"arm.CrN":`Crux Arm`,"arm.Con":`Connecting arm`,"arm.GC":`Galactic Centre`,"objekt.offenerHaufen":`Open cluster`,"objekt.bewegungsgruppe":`Moving group`,"objekt.kugelsternhaufen":`Globular cluster`,"objekt.sternhaufen":`Star cluster`,"objekt.maser":`Maser (spiral-arm tracer)`,"objekt.pulsar":`Pulsar`,"objekt.planetensystem":`Planetary system`,"objekt.sternhaufenText":`Stars that formed together from the same gas cloud and move together. Gaia has found thousands of new ones.`,"objekt.kugelText":`Ancient spherical clusters of 100,000 to millions of stars, mostly in the Milky Way's halo – almost as old as the Universe.`,"objekt.maserText":`Natural “microwave lasers” in star-forming regions. Radio telescopes measure their parallax extremely precisely – this is how the spiral arms were mapped.`,"objekt.pulsarText":`Rapidly rotating neutron star (supernova remnant) that emits radio pulses like a lighthouse. Distance mostly estimated from the dispersion.`,"objekt.planetensystemText":`Star with confirmed exoplanets (NASA Exoplanet Archive).`,"objekt.abstandZentrum":`Distance from the centre`,"objekt.hoehe":`Height above the plane`,"objekt.mitglieder":`Members (Gaia)`,"objekt.alter":`Age`,"objekt.mrdJahre":`Gyr`,"objekt.mioJahre":`Myr`,"objekt.radius50":`Radius (half of the stars)`,"objekt.qualitaet":`Quality (CST)`,"objekt.zuverlaessig":`reliable`,"objekt.unsicher":`uncertain`,"objekt.metall":`Metallicity [Fe/H]`,"objekt.metallarm":`very metal-poor (old)`,"objekt.spiralarm":`Spiral arm`,"objekt.parallaxeFehler":`Parallax error`,"objekt.rotation":`Rotation period`,"objekt.proSekunde":`ms · {n}× per second`,"objekt.sekunden":`seconds`,"objekt.art":`Type`,"objekt.planeten":`Planets`,"objekt.hinfliegen":`fly there`,"objekt.daten":`Data`,"vorlage.alles":`Everything`,"vorlage.zwillinge":`Solar twins`,"vorlage.riesen":`Red giants`,"vorlage.zwerge":`White dwarfs`,"vorlage.schnell":`Fast stars > 150 km/s`,"vorlage.scheibe":`Thin disc |z| < 300 pc`,"vorlage.kpc":`Within 1 kpc`,"vorlage.auffaellige":`Anomalies only`,"galaxis.demoLeer":`Demo empty → “Data” tab`,"galaxis.katalogLeer":`Gaia catalogue empty → “Data” tab`,"galaxis.serverWeg":`Server not reachable – retrying ({fehler})`,"galaxis.serverDa":`Server reachable again.`,"galaxis.demoErzeugt":`Demo galaxy created.`,"galaxis.neueSterne":`{n} new stars loaded – map updated.`,"galaxis.schichtZeile":`{n} stars · {mb} · distance: {quelle}`,"galaxis.ausgewertet":`{n} stars evaluated (with WISE infrared)`,"galaxis.detektorFehler":`Aborted during the last evaluation: {namen} – their hit count is not meaningful (details in the server log).`,"galaxis.zufallErwartet":`Expected from chance/measurement errors:`,"galaxis.hintergrundZeile":`↳ plus {erwartet} ± {fehler} from galaxies that happen to lie behind a star`,"galaxis.zufallZeile":`{titel} ~{erwartet} of {treffer}`,"galaxis.unzuverlaessig":`{n} unreliable measurements excluded`,"galaxis.ohneVertrauenswert":`Stars with unreliable astrometry are already rejected while loading`,"galaxis.ungeprueft":`, {n} not yet checked`,"galaxis.zwischenstand":`Interim result`,"galaxis.nichtAusgewertet":`<span style="color:var(--gelb)">not evaluated yet</span> – stars have no markers yet.`,"galaxis.wirdAngehalten":`Stopping …`,"galaxis.anhalten":`Stop`,"galaxis.fortsetzen":`Resume {quelle}`,"galaxis.laden":`Load {quelle} tier S`,"galaxis.ansichtTitel":`Reload the view with the current state`,"galaxis.ansicht":`↻ View`,"galaxis.auswertenTitel":`Run the detectors (IR, RUWE, velocity, HR) on all loaded stars now`,"galaxis.auswerten":`Evaluate`,"galaxis.restzeit":`about {dauer} left`,"galaxis.pausiert":`⏸ Paused:`,"galaxis.anonym":`Tip: with a free ESA account (“Log in” above) loading is faster.`,"galaxis.erzeugeDemo":`Creating demo …`,"galaxis.demoNeu":`Recreate demo`,"galaxis.demoErzeugen":`Create demo galaxy`,"galaxis.demoText":`Synthetic Milky Way (disc, spiral arms, bar), “observed” as Gaia would: with a magnitude limit and dust. The objects (clusters, pulsars …) are still real.`,"galaxis.werteAus":`Evaluating …`,"galaxis.ausgewertetMeldung":`Detectors evaluated – markers updated.`,"galaxis.auswertungFehler":`Evaluation: {fehler}`,"galaxis.katalogeFehlen":`Not all catalogues reachable: {liste}`,"galaxis.objekteFehler":`Objects could not be loaded: {fehler}`,"galaxis.nichtErreichbar":`not reachable`,"galaxis.farbeArm":`colour = spiral arm`,"galaxis.ladeSterne":`loading stars …`,"galaxis.sterneFehler":`Stars could not be loaded: {fehler}`,"galaxis.passen":`<b>{n}</b> stars match the filter.`,"galaxis.stichprobe":`Shown: uniform sample of {n}`,"galaxis.alleGezeigt":`All {n} are shown`,"galaxis.nachgeladen":`+ <b>{n}</b> loaded on zooming in.`,"galaxis.mehrBeimZoomen":`– more are loaded when zooming in.`,"galaxis.plaketteSterne":`<b>{n}</b> stars`,"galaxis.plaketteStichprobe":`<b>{n}</b> of {gesamt} stars <span title="Uniform sample – more are loaded when zooming in">(sample)</span>`,"galaxis.plaketteObjekte":`<b>{n}</b> objects`,"galaxis.nachladenFehler":`Loading more stars failed: {fehler}`,"galaxis.katalogLeerMeldung":`The catalogue is still empty – load it in the “Data” tab first.`,"galaxis.filterAngewendet":`Filter applied: {n} stars match.`,"galaxis.gefunden":`Found: {name}`,"galaxis.positionVon":`Position of {name}`,"galaxis.nichtsGefunden":`Nothing found.`,"galaxis.exportLaeuft":`Creating export …`,"galaxis.exportAbgeschnitten":`Export contains only the {n} nearest of {gesamt} matching stars – narrow the filter to get all of them.`,"galaxis.exportFertig":`Export: {n} stars.`,"galaxis.exportFehler":`Export failed: {fehler}`,"pruefui.ladeFehler":`Vetting list could not be loaded: {fehler}`,"pruefui.artefakt":`Artefact`,"pruefui.natuerlich":`Natural`,"pruefui.ungeklaert":`Unexplained`,"pruefui.ungeprueft":`Not vetted`,"pruefui.inListe":`{n} candidates in the list. Automatic assessment ≠ decision – you set the status.`,"pruefui.ausgeblendet":`({n} from another origin hidden – see “Origin”)`,"pruefui.ungeprueftKlein":`not vetted`,"pruefui.leer":`No candidates yet. Add hits from the info panel or with “Add IR hits”.`,"pruefui.keineIr":`There are no infrared hits in the current view.`,"pruefui.nichts":`Nothing to vet.`,"pruefui.nichtGestartet":`Vetting not started: {fehler}`,"pruefui.titel":`Vetting`,"pruefui.hinzu":`Add to vetting list`,"pruefui.ausschlaggebend":`Decisive: {liste}`,"pruefui.nochNicht":`Not vetted yet`,"pruefui.entscheidung":`Your decision`,"pruefui.notiz":`Note`,"pruefui.notizBeispiel":`e.g. checked W3/W4 in ESASky: neighbour 8″ away …`,"pruefui.neuPruefen":`Vet again`,"pruefui.jetztPruefen":`Vet now`,"pruefui.entfernen":`Remove from list`,"pruefui.geprueftAm":`Vetted: {zeit}`,"anm.angemeldet":`Logged in`,"anm.angemeldetAls":`<span style="color:var(--gruen)">✓ Logged in as <b>{benutzer}</b></span> – queries use your own queue.`,"anm.gespeichert":`Credentials stored – login happens with the next query.`,"anm.anonym":`Currently <b>anonymous</b> (shared queue).`,"anm.pruefe":`Checking with the ESA archive …`,"anm.angemeldetPunkt":`Logged in.`,"anm.abgemeldet":`Logged out – credentials deleted.`,"eigenschaft.entfernung":`Distance`,"eigenschaft.tempo":`Velocity`,"eigenschaft.leuchtkraft":`Absolute magnitude M_G (smaller = more luminous)`,"eigenschaft.farbe":`Colour BP−RP`,"eigenschaft.infrarot":`Infrared colour W1−W3`,"eigenschaft.hoehe":`Height above the Galactic plane`,"eigenschaft.ruwe":`RUWE (wobble)`,"treffer.gaiaBahnKurz":`orbit measured`,"treffer.gaiaBahn":`Gaia DR4 itself measured the motion around a companion – stronger evidence than RUWE`,"licht.titel":`Light curve`,"licht.einleitung":`Does the star get fainter now and then? Individual measurements from Gaia DR4 (2014–2020).`,"licht.laden":`Load light curve`,"licht.neu":`Reload`,"licht.laedt":`Loading from the Gaia archive … this can take a minute.`,"licht.dips":`{n} confirmed dips, the deepest by {t} %`,"licht.dipEiner":`1 confirmed dip by {t} %`,"licht.einzelne":`No confirmed dip. Conspicuous G measurements: {n}, of which {w} are refuted by the BP/RP colour channels (instrumental)`,"licht.schwankt":`Constantly variable (±{s} %), mostly downwards – typical of a close binary`,"licht.ruhig":`No dip in {n} measurements`,"licht.zu_wenig":`Only {n} usable measurements – too few for a statement`,"licht.kein_partner":`This star has no unambiguous counterpart in DR4.`,"licht.natuerlich":`Natural explanation: usually a companion passing in front of the star, or dust.`,"licht.gegenprobe":`Cross-check: {n} equally strong confirmed brightenings`,"licht.grenze":`{n} measurements on {t} days, scatter {s} %. Often weeks lie in between – Gaia misses most short dips.`,"licht.dipZeile":`{j}: −{t} % ({s} σ)`,"licht.achse":`Brightness relative to the median, {a} to {b}`,"bahn.titel":`Orbit in the Milky Way`,"bahn.einleitung":`Exact orbit over ±500 Myr, integrated numerically with <b>galpy</b> in the McMillan (2017) mass model of the Milky Way – discs, bulge, gas and dark matter.`,"bahn.berechnen":`Compute orbit`,"bahn.rechnet":`computing orbit … {s} s`,"bahn.ohneC":`(galpy's C extension is not available on this machine: ~10–20 s)`,"bahn.fehler":`Orbit computation failed`,"bahn.neuZeigen":`Show orbit again`,"bahn.duenneScheibe":`Thin disc`,"bahn.dickeScheibe":`Thick disc`,"bahn.halo":`Halo`,"bahn.hercules":`Hercules stream`,"bahn.ohneRvEinordnung":`Classification needs a radial velocity (full 3D motion).`,"bahn.peri":`Closest approach to the centre`,"bahn.apo":`Farthest point`,"bahn.zmax":`Max. height above the plane`,"bahn.zugehoerigkeit":`Membership (Bensby et al. 2014)`,"bahn.ohneRv":`<b>Radial velocity unknown</b> – assumed to be 0. The orbit is therefore only one possibility, not a measurement.`,"bahn.legende":`On the map: blue = past, orange = future. On the cosmic timeline a white dot marks the exact position at the selected time (the stars themselves follow the fast approximation). Model {modell} (R₀ = {r0} kpc, v₀ = {v0} km/s) · computing time {s} s.`,"karte.schema":`Milky Way schematic · model, not a measurement`,"karte.sgra":`Sgr A* · central black hole`,"karte.zentrum":`→ Galactic centre  l = 0°`,"karte.drehrichtung":`Rotation  l = 90°`,"karte.antizentrum":`Anticentre  l = 180°`,"karte.nordpol":`Galactic north pole ↑`,"karte.planetenSchema":`Orbits schematic, not to scale`,"mb.titel":`Co-moving stars`,"mb.einleitung":`Nearby stars moving at the same speed in the same direction – a hint of a common origin.`,"mb.umkreis":`Radius (pc)`,"mb.dv":`Velocity difference up to (km/s)`,"mb.finden":`Find co-moving stars`,"mb.sucht":`searching …`,"mb.anzahl":`{n} co-moving stars`,"mb.zufall":`chance: ~{n}`,"mb.sicher":`{sicher} confirmed with full 3D velocity, {kandidaten} candidates (radial velocity missing). Checked: {geprueft} stars within the radius.`,"mb.gebunden":`<b>{n} of them probably gravitationally bound</b> – a wide binary or multiple: same distance, and the velocity difference is below the escape velocity (mass roughly from the luminosity: {m} solar masses). The others only share a common origin.`,"mb.niemand":`Nobody moves along – probably a loner (or the catalogue is still incomplete here).`,"mb.deutlich":`Clearly more than expected by chance: this points to a real group (e.g. a cluster or a binary).`,"mb.kaum":`Hardly more than expected by chance – don't over-interpret.`,"mb.entfernt":`{n} pc away`,"mb.bestaetigt":`3D confirmed`,"mb.kandidat":`candidate`,"mb.gebundenKurz":`bound`,"mb.gezeigt":`Shown: the {n} nearest in the list; all {alle} on the map.`,"mb.monteCarlo":`<b>Measurement errors included:</b> {n} of {alle} co-move with at least 90 % probability ({z} draws within the Gaia errors, including the coupling of parallax and proper motion).`,"mb.prozent":`{p} %`,"bahn.faecherRechnet":`computing the orbit fan from the measurement errors …`,"bahn.faecher":`In brackets: range from {n} possible orbits within the measurement errors (16th–84th percentile, ≈ ±1σ). Shown on the map as a faint fan.`,"bahn.ohneFehler":`The measurement errors for this star are not loaded yet – hence a single orbit without range.`,"guete.titel":`How good are the detectors?`,"guete.einleitung":`Measured, not claimed: artificial anomalies of known strength were built into real stars (injection–recovery), known objects from the literature were checked, and the group search was run around every known cluster.`,"guete.stichprobe":`Sample: {n} real stars, {k} test cases per strength.`,"guete.zeile":`Base rate {grund} % · 50 % recovered from {schwelle}`,"guete.nieErreicht":`never (up to the strongest test size)`,"guete.karte":`Sensitivity map at {s} {e}: share recovered per distance × star type (%)`,"guete.testfaelle":`test cases`,"guete.gold":`Gold standard (known objects from the literature)`,"guete.goldZeile":`{gefunden} of {geprueft} recovered · {fehl} false alarms in {gegen} counter-checks`,"guete.pma":`Hipparcos–Gaia proper-motion anomaly (Kervella et al. 2022): {auch} of {geprueft} also flagged by RUWE ({q}) – an overlap, not a 100 % target: the anomaly sees wide orbits over 25 years, RUWE close ones`,"guete.bahnenEigene":`Binary orbits from Gaia itself: {gefunden} of {geprueft} are reported ({q}). Not an independent test – the detector takes these solutions over directly; {ueber} more shine visibly and are deliberately not reported.`,"guete.bahnen":`Gaia orbital solutions (wobble proven): {gefunden} of {geprueft} reported ({q}); {ueber} more sit above the main sequence (bright companion, deliberately not reported)`,"guete.gruppen":`Group search vs. Hunt & Reffert (2023)`,"guete.gruppenZeile":`{gefunden} of {n} known clusters recovered (within 250 pc, part of the sky fully loaded). By distance:`,"statisch.nurLokal":`Not available in the online demo – this needs the Python server. Run the program locally (see the README) and everything works.`,"statisch.nichtInAuswahl":`This star is not part of the online demo's selection (locally, all loaded stars are available).`,"statisch.sucheLeer":`Please enter a Gaia ID or an object name.`,"statisch.sucheOffline":`“{q}” is not an object of the built-in catalogues. Free name search via SIMBAD needs the server (run locally).`,"statisch.keineLiveDaten":`Online demo: live data from the Gaia archive and SIMBAD is only available in the local version.`,"allgemein.erklaerung":`Show explanation`,"galaxis.kachelnKurz":`{n}/{gesamt}`,"galaxis.markierungenKurz":`<b>{n}</b> unusual stars marked`,"galaxis.zwischenstandInfo":`Not all sky tiles are loaded yet – the detector thresholds may still shift slightly with more stars.`,"galaxis.details":`Evaluation details`,"zeit.grafikFehlt":`The cosmic timeline needs a graphics card that can compute in 32-bit textures.`,"zeit.feldFehlt":`Milky Way force field could not be loaded: {fehler}`,"zeit.hinweisKosmischKurz":`Stars around today's Sun – more …`,"statisch.titel":`Online demo`,"statisch.hinweis":`{n} real Gaia stars`,"statisch.grundlage":`Based on <b>{n}</b> stars, <b>{m}</b> of them unusual`,"statisch.karte":`{n} real Gaia stars, as of {datum}. Filters, orbits, group search and vetting are in the local version.`,"statisch.schliessen":`Close notice`,"statisch.lokal":`Install locally`,"gr.titel":`Find groups nearby`,"gr.einleitung":`Searches for star clusters and moving groups without prior knowledge: stars that are close together <b>and</b> move alike (HDBSCAN, then the convergent-point method for perspective-correct members). Finds are compared with the cluster catalogue of Hunt &amp; Reffert (2023).`,"gr.umkreis":`Radius (pc)`,"gr.finden":`Find groups`,"gr.rechnet":`searching for groups … {s} s`,"gr.fehler":`Group search failed`,"gr.anzahl":`{n} groups`,"gr.zufall":`Control sample: {n}`,"gr.zusammenfassung":`Checked: {geprueft} precisely measured stars within {r} pc. {verworfen} further candidates without sufficient significance discarded.`,"gr.verkleinert":`Too many stars – only the nearest {r} pc were searched.`,"gr.keine":`No significant group found.`,"gr.zufallHinweis":`In the control sample with shuffled motions, {n} groups passed – expect about this many chance hits here.`,"gr.zufallNull":`Control sample with shuffled motions: no chance group – the finds are real concentrations in position and motion.`,"gr.bekannt":`known: {name}`,"gr.unbekannt":`not in the catalogue`,"gr.unbekanntHinweis":`“Not in the catalogue” does not yet mean “newly discovered”: it may be the tail of a known cluster, part of a large association or a group from more recent work. Check: do the members lie on a common isochrone in the HR diagram? What do SIMBAD and VizieR say about this region?`,"gr.zeile":`{n} stars ({sicher} secure) · {d} pc · r50 {r} pc · dispersion {s} km/s · significance {sig} σ · contrast {k}×`,"gr.raum":`Common space motion (U, V, W): {u}, {v}, {w} km/s`,"gr.alle":`Highlight all groups`,"gr.legende":`Click a group to highlight its members on the map and in the HR diagram. Significance = cluster significance test of Hunt & Reffert (2021): are the members significantly denser than the neighbouring field stars? Shown from 3σ. “Secure” = members with at least 50 % probability after the method of Sanders (1971). Contrast = how many times more stars with this motion than expected by chance at that star density. Computing time {s} s.`,"lasso.titel":`Lasso selection`,"lasso.sterne":`{n} stars`,"lasso.kegel":`The lasso covers <b>all distances behind the outline</b> (a cone). Rotate the map to see whether the stars also belong together in depth – they are highlighted in the HR diagram.`,"lasso.distMedian":`Distance (median)`,"lasso.spanne":`Range`,"lasso.tempoMedian":`Speed (median)`,"lasso.mitRv":`with radial velocity`,"lasso.auffaellig":`Anomalies in the selection`,"lasso.csv":`Save selection as CSV`,"lasso.pruefliste":`Add anomalies to vetting list ({n})`},su=`gaia-scanner:sprache`,cu={de:au,en:ou};function lu(){let e=e=>e===`de`||e===`en`;try{let t=typeof location<`u`?new URLSearchParams(location.search).get(`lang`):null;if(e(t))return t;let n=typeof localStorage<`u`?localStorage.getItem(su):null;if(e(n))return n}catch{}let t=typeof navigator<`u`?navigator.language?.slice(0,2):`de`;return t===`de`?`de`:t?`en`:`de`}var uu=lu();function K(e,t,n=uu){let r=cu[n][e]??au[e];return t?r.replace(/\{(\w+)\}/g,(e,n)=>n in t?String(t[n]):e):r}function du(e=uu){return e===`de`?`de-DE`:`en-US`}function fu(e){try{localStorage.setItem(su,e)}catch{}let t=new URL(location.href);t.searchParams.delete(`lang`),location.href=t.toString()}function pu(e=document){let t=(t,n)=>e.querySelectorAll(`[${t}]`).forEach(e=>n(e,K(e.getAttribute(t))));t(`data-i18n`,(e,t)=>{e.textContent=t}),t(`data-i18n-html`,(e,t)=>{e.innerHTML=t}),t(`data-i18n-title`,(e,t)=>{e.title=t}),t(`data-i18n-placeholder`,(e,t)=>{e.placeholder=t}),t(`data-i18n-aria`,(e,t)=>{e.setAttribute(`aria-label`,t)}),typeof document<`u`&&(document.documentElement.lang=uu)}function mu(e){return`${e}${e.includes(`?`)?`&`:`?`}lang=${uu}`}async function hu(e,t){let n=await fetch(mu(e),t);if(!n.ok){let e=`${n.status} ${n.statusText}`;try{e=(await n.json()).detail??e}catch{}throw Error(typeof e==`string`?e:JSON.stringify(e))}return n.json()}var gu={konfig:()=>hu(`/api/konfig`)};function _u(e,t){let n=new Set(e.id.werte),r=[];for(let e=0;e<t.anzahl;e++)n.has(t.id.werte[e])||r.push(e);let i=e.anzahl+r.length,a=(t,n)=>{let a=new Float32Array(i);return a.set(t),r.forEach((t,r)=>a[e.anzahl+r]=n[t]),a},o=(t,n)=>{let a=new Uint8Array(i);return a.set(t),r.forEach((t,r)=>a[e.anzahl+r]=n[t]),a};return{anzahl:i,id:e.id.ergaenzt(t.id,r),x:a(e.x,t.x),y:a(e.y,t.y),z:a(e.z,t.z),vx:a(e.vx,t.vx),vy:a(e.vy,t.vy),vz:a(e.vz,t.vz),bp_rp:a(e.bp_rp,t.bp_rp),abs_g:a(e.abs_g,t.abs_g),dist:a(e.dist,t.dist),ruwe:a(e.ruwe,t.ruwe),ir_farbe:a(e.ir_farbe,t.ir_farbe),fidelity:a(e.fidelity,t.fidelity),flags:o(e.flags,t.flags),planeten:o(e.planeten,t.planeten),rv_bekannt:o(e.rv_bekannt,t.rv_bekannt),argus:o(e.argus,t.argus)}}var vu={validierung:()=>hu(`/api/galaxis/validierung`),bahn:(e,t)=>hu(`/api/galaxis/bahn/${t}?quelle=${e}`),lichtkurve:(e,t)=>hu(`/api/galaxis/lichtkurve/${t}?quelle=${e}`),haufen:(e,t,n)=>hu(`/api/galaxis/haufen/${t}?quelle=${e}&radius=${n}`),mitbeweger:(e,t,n,r)=>hu(`/api/galaxis/mitbeweger/${t}?quelle=${e}&radius=${n}&dv=${r}`),status:()=>hu(`/api/galaxis/status`),download:(e,t)=>hu(`/api/galaxis/download`,{method:`POST`,headers:{"Content-Type":`application/json`},body:JSON.stringify({aktion:e,release:t})}),demo:()=>hu(`/api/galaxis/demo`,{method:`POST`}),auswerten:e=>hu(`/api/galaxis/auswerten?quelle=${e}`,{method:`POST`}),objekte:()=>hu(`/api/galaxis/objekte`),planeten:e=>hu(`/api/galaxis/planeten?quelle=${e}`),stern:(e,t)=>hu(`/api/galaxis/stern/${t}?quelle=${e}`),live:(e,t)=>hu(`/api/galaxis/stern/${t}/live?quelle=${e}`),suche:(e,t)=>hu(`/api/galaxis/suche?quelle=${e}&q=${encodeURIComponent(t)}`),async sterne(e,t){let n,r;{let i=await fetch(mu(`/api/galaxis/sterne?quelle=${e}`),{method:`POST`,headers:{"Content-Type":`application/json`},body:JSON.stringify(t)});if(!i.ok)throw Error((await i.json().catch(()=>({}))).detail??i.statusText);({kopf:n,spalten:r}=nu(await i.arrayBuffer()))}let i=iu(n,r);return{feld:{anzahl:n.anzahl,id:new eu(i.id),x:i.x,y:i.y,z:i.z,vx:i.vx,vy:i.vy,vz:i.vz,bp_rp:i.bp_rp,abs_g:i.abs_g,dist:i.distanz_pc,ruwe:i.ruwe,ir_farbe:i.ir_farbe,fidelity:i.fidelity,flags:i.flags,planeten:i.planeten,rv_bekannt:i.rv_bekannt,argus:i.argus},gesamt:n.gesamt,grenze:n.zufall_grenze,rest:n.rest_vorhanden}},async exportiere(e,t){let n=await fetch(mu(`/api/galaxis/export?quelle=${e}`),{method:`POST`,headers:{"Content-Type":`application/json`},body:JSON.stringify(t)});if(!n.ok)throw Error(n.statusText);let r=Number(n.headers.get(`X-Export-Geliefert`)??NaN),i=Number(n.headers.get(`X-Export-Passend`)??NaN);return{datei:await n.blob(),geliefert:r,passend:i}}},yu={status:()=>hu(`/api/argus`),rangliste:(e,t,n,r,i)=>hu(`/api/argus/rangliste?frage=${e}&anzahl=${t}&nur_neue=${n}&ohne_stoerung=${r}&nur_heller=${i}`),stern:(e,t)=>hu(`/api/argus/stern/${t}?quelle=${e}`),aehnliche:e=>hu(`/api/argus/aehnliche/${e}`)},bu={status:()=>hu(`/api/anmeldung`),anmelden:(e,t)=>hu(`/api/anmeldung`,{method:`POST`,headers:{"Content-Type":`application/json`},body:JSON.stringify({benutzer:e,passwort:t})}),abmelden:()=>hu(`/api/anmeldung`,{method:`DELETE`})},xu={liste:()=>hu(`/api/kandidaten`),hinzufuegen:(e,t)=>hu(`/api/kandidaten`,{method:`POST`,headers:{"Content-Type":`application/json`},body:JSON.stringify({eintraege:e.map(e=>({source_id:e,...t}))})}),aendern:(e,t)=>hu(`/api/kandidaten/${e}`,{method:`PATCH`,headers:{"Content-Type":`application/json`},body:JSON.stringify(t)}),loeschen:e=>hu(`/api/kandidaten/${e}`,{method:`DELETE`}),pruefen:e=>hu(`/api/kandidaten/pruefen`,{method:`POST`,headers:{"Content-Type":`application/json`},body:JSON.stringify({ids:e??null})}),exportUrl:`/api/kandidaten/export`},q=e=>document.querySelector(e),Su=e=>[...document.querySelectorAll(e)];function Cu(e,t=!1,n=t?7e3:4e3){let r=document.createElement(`div`);r.className=`toast${t?` fehler`:``}`,r.textContent=e,q(`#toasts`).appendChild(r),r.addEventListener(`click`,()=>r.remove()),setTimeout(()=>r.remove(),n)}function wu(e){let t=(Number(e.value)-Number(e.min))/(Number(e.max)-Number(e.min))*100;e.style.setProperty(`--p`,`${t}%`)}function J(e,t=2){return e==null||typeof e!=`number`||!Number.isFinite(e)?`–`:e.toLocaleString(du(),{minimumFractionDigits:t,maximumFractionDigits:t})}function Y(e){return typeof e!=`number`||!Number.isFinite(e)?`–`:Math.round(e).toLocaleString(du())}function X(e){return String(e??``).replace(/[&<>"']/g,e=>({"&":`&amp;`,"<":`&lt;`,">":`&gt;`,'"':`&quot;`,"'":`&#39;`})[e])}function Tu(e){return Number.isFinite(e)?e<.001?`< ${J(.1,1)}`:e>.999?`> ${J(99.9,1)}`:J(100*e,1):`–`}var Eu=648e3/Math.PI*149597870.7/9460730472580.799;function Du(e){if(!Number.isFinite(e)||e<0)return`–`;let t=Math.ceil(e/60);if(t<60)return`${t} min`;let n=Math.floor(t/60);if(n<24)return`${n} h ${t%60} min`;let r=Math.floor(n/24);return K(r===1?`zeit.tagStunden`:`zeit.tageStunden`,{tage:r,h:n%24})}function Ou(e,t=!1){let n=e>0?`+`:e<0?`−`:`±`,r=Math.abs(e),i=du();if(r>=1e9)return n+K(t?`zeit.mrdJahreKurz`:`zeit.mrdJahre`,{n:(r/1e9).toLocaleString(i,{maximumFractionDigits:2})});if(r>=1e6)return n+K(t?`zeit.mioJahreKurz`:`zeit.mioJahre`,{n:(r/1e6).toLocaleString(i,{maximumFractionDigits:r>=1e8?0:1})});let a=Math.round(r).toLocaleString(i);return n+(t?a:K(`zeit.jahre`,{n:a}))}var ku={Staub:{titel:`argus.staub`,info:`argus.staubInfo`},Infrarot:{titel:`argus.infrarot`,info:`argus.infrarotInfo`},Licht:{titel:`argus.licht`,info:`argus.lichtInfo`},Bewegung:{titel:`argus.bewegung`,info:`argus.bewegungInfo`},Seltenheit:{titel:`argus.seltenheit`,info:`argus.seltenheitInfo`}},Au={Staub:[`infrarot_ueberschuss`,`infrarot_offen`],Infrarot:[`infrarot_ueberschuss`,`infrarot_offen`],Licht:[`hr_sonderlinge`],Bewegung:[`unsichtbare_begleiter`,`schnelllaeufer`],Seltenheit:[`hr_sonderlinge`]},ju={demo:`argus.grundDemo`,zu_weit:`argus.grundWeit`,nicht_im_paket:`argus.grundPaket`,ohne_farbe:`argus.grundFarbe`,wenig_infrarot:`argus.grundInfrarot`,begleitwerte:`argus.grundBegleit`,ohne_w3_w4:`argus.grundW3`,messlage:`argus.grundMesslage`},Mu={ausgedehnt:`argus.stoerAusgedehnt`,nachbar:`argus.stoerNachbar`,wise_stoerung:`argus.stoerWise`},Nu={abs_g:{name:`argus.mAbsG`,einheit:`mag`,stellen:2,art:`mag`},bp_rp:{name:`BP−RP`,einheit:`mag`,stellen:3,art:`farbe`},g_j:{name:`J`,einheit:`mag`,stellen:2,art:`mag`},g_h:{name:`H`,einheit:`mag`,stellen:2,art:`mag`},g_ks:{name:`Ks`,einheit:`mag`,stellen:2,art:`mag`},g_w1:{name:`W1`,einheit:`mag`,stellen:2,art:`mag`},g_w2:{name:`W2`,einheit:`mag`,stellen:2,art:`mag`},g_w3:{name:`W3`,einheit:`mag`,stellen:2,art:`mag`},g_w4:{name:`W4`,einheit:`mag`,stellen:2,art:`mag`},lg_ruwe:{name:`RUWE`,einheit:``,stellen:2,art:`wert`},lg_rauschen:{name:`argus.mRauschen`,einheit:`mas`,stellen:2,art:`wert`},lg_tempo:{name:`argus.mTempo`,einheit:`km/s`,stellen:1,art:`wert`},farbguete:{name:`argus.mFarbguete`,einheit:``,stellen:3,art:`wert`}},Pu={abs_g:`argus.kAbsG`,lg_rauschen:`argus.kRauschen`,lg_tempo:`argus.kTempo`,farbguete:`argus.kFarbguete`},Fu=e=>e&&Pu[e]?K(Pu[e]):Iu(e),Iu=e=>{let t=e?Nu[e]:void 0;return t?t.name.startsWith(`argus.`)?K(t.name):t.name:``};function Lu(e){e=Math.max(e,1e-7);let t=100*(1-e),n=Math.min(4,Math.max(0,Math.ceil(-Math.log10(e))-1)),r=100-10**-n;return J(Math.min(Math.floor(t*10**n)/10**n,r),n)}var Ru=e=>Math.min(1,Math.max(.01,-Math.log10(Math.max(e,1e-6))/6));function zu(e){let t=Nu[e.merkmal];if(!t)return``;let n=e=>J(Math.abs(e)<.5*10**-t.stellen?0:e,t.stellen);return K(`argus.begruendung`,{name:Iu(e.merkmal),gemessen:n(e.gemessen)+(t.einheit?` ${t.einheit}`:``),erwartet:n(e.erwartet),von:n(e.von),bis:n(e.bis),abweichung:Bu(e.merkmal,e.gemessen-e.erwartet)})}function Bu(e,t,n){let r=e?Nu[e]:void 0;return!r||t===null?``:K(r.art===`mag`?t<0?`argus.heller`:`argus.schwaecher`:r.art===`farbe`?t>0?`argus.roeter`:`argus.blauer`:t>0?`argus.hoeher`:`argus.niedriger`,{d:J(Math.abs(t),n??r.stellen)+(r.einheit?` ${r.einheit}`:``)})}function Vu(e,t,n){let r=e.filter(e=>e.gemeldet);if(r.length){let e=[...new Set(r.flatMap(e=>Au[e.id]??[]))].filter(e=>t.includes(e));return e.length?K(`argus.auch`,{namen:e.map(n).join(`, `)}):K(t.length?`argus.andererGrund`:`argus.nurArgus`)}return t.length?K(`argus.nurDetektor`,{namen:t.map(n).join(`, `)}):``}var Hu=class{k;status=null;frage=`Staub`;liste=null;token=0;constructor(e){this.k=e}get vorhanden(){return this.status?.vorhanden===!0}async init(){try{this.status=await yu.status()}catch{this.status=null}if(!this.vorhanden)q(`#ar-inhalt`).innerHTML=`<div class="hinweis">${K(`argus.fehlt`)}</div>`;else{q(`#ar-karte`).addEventListener(`change`,e=>this.k.ebene.schalte(e.target.checked));for(let e of[`#ar-neu`,`#ar-sauber`,`#ar-heller`])q(e).addEventListener(`change`,()=>this.ladeListe());q(`#ar-hervor`).addEventListener(`click`,()=>{let e=this.k.hebeHervor(this.liste?.sterne.map(e=>e.source_id)??[]);this.k.meldung(K(`argus.hervorgehoben`,{n:Y(e)}))}),this.zeigeFragen(),this.zeigeGuete()}}geoeffnet(){this.vorhanden&&(q(`#ar-karte`).checked=this.k.ebene.an(),this.liste||this.ladeListe())}zeigeFragen(){q(`#ar-fragen`).innerHTML=this.status.fragen.map(e=>`
      <div class="ebene ar-frage ${e.id===this.frage?`gewaehlt`:``}" data-frage="${e.id}" role="button" tabindex="0" aria-pressed="${e.id===this.frage}">
        <span class="farbpunkt" style="color:${Gl}"></span><span>${K(ku[e.id].titel)}</span><span class="anzahl">${Y(e.gemeldet)}</span>
      </div>`).join(``),q(`#ar-info`).innerHTML=K(ku[this.frage].info),q(`#ar-grenze`).classList.toggle(`versteckt`,this.frage!==`Licht`),Su(`[data-frage]`).forEach(e=>{let t=()=>{this.frage=e.dataset.frage,q(`#ar-heller`).checked=this.frage===`Staub`,this.zeigeFragen(),this.ladeListe()};e.addEventListener(`click`,t),e.addEventListener(`keydown`,e=>{(e.key===`Enter`||e.key===` `)&&(e.preventDefault(),e.stopPropagation(),t())})});for(let e of[`#ar-sauber-zeile`,`#ar-heller-zeile`])q(e).classList.toggle(`versteckt`,![`Staub`,`Infrarot`].includes(this.frage))}async ladeListe(){let e=++this.token,t=q(`#ar-liste`),n=[`Staub`,`Infrarot`].includes(this.frage);t.innerHTML=`<div class="lade-text">${K(`argus.laedt`)}</div>`;try{let r=await yu.rangliste(this.frage,100,q(`#ar-neu`).checked,n&&q(`#ar-sauber`).checked,n&&q(`#ar-heller`).checked);if(e!==this.token)return;this.liste=r,q(`#ar-zahl`).textContent=K(`argus.passend`,{n:Y(r.passend),alle:Y(r.durchsucht)}),t.innerHTML=r.sterne.map(e=>`
        <div class="zeile" data-id="${e.source_id}" title="${X(e.source_id)}">
          <span class="id">${Y(e.platz)} · ${X(e.source_id)}</span><span class="wert" title="${X(Iu(e.merkmal))}">${X(Fu(e.merkmal))}</span>
          <span class="neben">${e.abweichung===null?``:`<b>${X(Bu(e.merkmal,e.abweichung,e.merkmal===`farbguete`||e.merkmal===`bp_rp`?2:1))}</b> · `}${e.detektoren.map(e=>`<i class="ar-punkt" style="background:${Hl[e]}" title="${X(this.k.detektorTitel(e))}"></i>`).join(``)}${J(e.distanz_pc,0)} pc · G ${J(e.phot_g_mean_mag,1)}${n&&e.stoerungen.length?` · <span class="ar-warnung" title="${X(e.stoerungen.map(e=>K(Mu[e])).join(` · `))}">${K(`argus.stoerKurz`)}</span>`:``}</span>
        </div>`).join(``)||`<p class="kleingedruckt">${K(`argus.leer`)}</p>`,t.querySelectorAll(`[data-id]`).forEach(e=>e.addEventListener(`click`,()=>{this.k.demo()?this.k.meldung(K(`argus.demoListe`)):this.k.oeffne(e.dataset.id)}))}catch(n){e===this.token&&(t.innerHTML=`<div class="hinweis">${X(n.message)}</div>`)}}zeigeGuete(){let e=this.status.guete,t=(e,t=0)=>`${J(100*e,t)} %`,n=(e,t)=>`<tr><td>${e}</td><td class="mono">${t}</td></tr>`;q(`#ar-guete`).innerHTML=`<p class="kleingedruckt">${K(`argus.gueteText`,{n:Y(e.pruefsterne)})}</p><table class="ar-tabelle">
      ${n(K(`argus.gStaub`),[`0.5`,`1.0`,`2.0`].map(n=>t(e.aufgaben[`staub_${n}`])).join(` / `))}
      ${n(K(`argus.gWise`),[`0.2`,`0.5`].map(n=>t(e.aufgaben[`wise_${n}`])).join(` / `))}
      ${n(K(`argus.gVertauscht`),t(e.aufgaben.vertauscht))}
      ${n(K(`argus.gDunkel`),[`0.2`,`0.5`,`1.0`].map(n=>t(e.verdunkelung_nachgeprueft[n])).join(` / `))}
      ${n(K(`argus.gScheiben`,{n:Y(e.staubscheiben.anzahl)}),`${J(e.staubscheiben.roc,3)}`)}
      ${n(K(`argus.gMelde`),t(e.meldequote_vier,2))}</table>
      <p class="kleingedruckt">${K(`argus.gueteHinweis`)}</p>`}lade(e,t){if(!this.vorhanden)return null;let n=yu.stern(t,e);return n.catch(()=>{}),n}async imPanel(e,t,n,r,i,a){if(!e||!n){e?.remove();return}e.innerHTML=`<h3>${K(`argus.titel`)}</h3><div class="lade-text">${K(`argus.prueft`)}</div>`;let o;try{o=await n}catch(t){i()&&(e.innerHTML=`<h3>${K(`argus.titel`)}</h3><div class="hinweis">${X(t.message)}</div>`);return}i()&&(e.innerHTML=`<h3>${K(`argus.titel`)}</h3>${Uu(o,r,this.k.detektorTitel)}`,[`demo`,`zu_weit`,`nicht_im_paket`].some(e=>o.gruende.includes(e))||this.aehnliche(e,t,i,a))}aehnliche(e,t,n,r){let i=document.createElement(`button`),a=document.createElement(`div`);i.className=`knopf breit`,i.textContent=K(`argus.aehnliche`),e.append(i,a),i.addEventListener(`click`,async()=>{i.disabled=!0,a.innerHTML=`<div class="lade-text">${K(`argus.vergleicht`)}</div>`;try{let e=await yu.aehnliche(t);if(!n())return;let i=e.sterne.filter(e=>e.argus).length;a.innerHTML=`<p class="kleingedruckt">${K(`argus.aehnlicheText`,{n:Y(e.sterne.length),alle:Y(e.verglichen),auch:Y(i)})}</p><div class="liste">${e.sterne.map(e=>`
          <div class="zeile" data-id="${e.source_id}"><span class="id">${X(e.source_id)}</span><span class="wert">${J(e.distanz_pc,0)} pc</span>
          <span class="neben">${e.argus?`<i class="ar-punkt" style="background:${Gl}" title="${X(K(`argus.gemeldet`))}"></i>`:``}${e.detektoren.map(e=>`<i class="ar-punkt" style="background:${Hl[e]}" title="${X(this.k.detektorTitel(e))}"></i>`).join(``)}M<sub>G</sub> ${J(e.abs_g,1)} · BP−RP ${J(e.bp_rp,2)}</span></div>`).join(``)}</div>`,a.querySelectorAll(`[data-id]`).forEach(e=>e.addEventListener(`click`,()=>this.k.oeffne(e.dataset.id))),r.anzahl&&this.k.hebeHervor([t,...e.sterne.map(e=>e.source_id)])}catch(e){n()&&(a.innerHTML=`<div class="hinweis">${X(e.message)}</div>`)}finally{i.disabled=!1}})}};function Uu(e,t,n){let r=e.gruende.filter(e=>e in ju);if(!e.beurteilt)return`<div class="hinweis"><b>${K(`argus.nichtBeurteilbar`)}</b> ${r.map(e=>K(ju[e])).join(` `)}</div>`;let i=e.fragen.filter(e=>e.gemeldet),a=e.fragen.filter(e=>!e.gemeldet),o=e=>{if(!e.beurteilbar){let t=e.id===`Staub`?`ohne_w3_w4`:`messlage`;return`<div class="ar-reihe"><span>${K(ku[e.id].titel)}</span><span class="dim">${K(`argus.nichtBeurteilbarKurz`)}</span><p>${K(ju[t])}</p></div>`}return`<div class="ar-reihe"><span>${K(ku[e.id].titel)}</span><span class="mono">${K(`argus.als`,{p:Lu(e.anteil??1)})}</span>
      <div class="ar-balken" title="${X(K(`argus.balkenInfo`))}"><i style="width:${100*Ru(e.anteil??1)}%"></i></div>
      ${e.begruendung?`<p>${zu(e.begruendung)}</p>`:``}</div>`},s=i.some(e=>e.id===`Staub`||e.id===`Infrarot`),c=i.map(e=>`
    <div class="treffer-karte" style="color:${Gl}"><div class="t">${K(ku[e.id].titel)}<span class="mono">${e.platz?K(`argus.platz`,{n:Y(e.platz)}):``}</span></div>
      <p>${K(`argus.auffaelligAls`,{p:Lu(e.anteil??0)})}</p>
      ${e.begruendung?`<p class="mono" style="font-size:11.5px">${zu(e.begruendung)}</p>`:e.id===`Seltenheit`?`<p>${K(`argus.seltenText`)}</p>`:``}
      ${e.id===`Licht`&&e.begruendung?.merkmal===`abs_g`?`<p><b>${K(`argus.vorsicht`)}</b> ${K(`argus.lichtGrenze`)}</p>`:``}</div>`).join(``),l=Vu(e.fragen,t,n);return`${c||`<p class="kleingedruckt">${K(`argus.keineMeldung`)}</p>`}
    ${s&&e.stoerungen.length?`<div class="hinweis"><b>${K(`argus.vorsicht`)}</b> ${e.stoerungen.map(e=>K(Mu[e])).join(` `)}</div>`:``}
    ${l?`<p class="kleingedruckt">${X(l)}</p>`:``}
    ${a.length?`<details class="erweitert"><summary>${K(i.length?`argus.uebrige`:`argus.alleFragen`)}</summary>${a.map(o).join(``)}</details>`:``}`}var Wu=[{id:`entfernung`,titel:K(`eigenschaft.entfernung`),einheit:`pc`,wert:(e,t)=>e.dist[t],log:!0},{id:`tempo`,titel:K(`eigenschaft.tempo`),einheit:`km/s`,log:!0,wert:(e,t)=>Number.isFinite(e.vx[t])?Math.hypot(e.vx[t],e.vy[t]||0,e.vz[t]||0):NaN},{id:`leuchtkraft`,titel:K(`eigenschaft.leuchtkraft`),einheit:`mag`,wert:(e,t)=>e.abs_g[t]},{id:`farbindex`,titel:K(`eigenschaft.farbe`),einheit:`mag`,wert:(e,t)=>e.bp_rp[t]},{id:`infrarot`,titel:K(`eigenschaft.infrarot`),einheit:`mag`,wert:(e,t)=>e.ir_farbe[t]},{id:`hoehe`,titel:K(`eigenschaft.hoehe`),einheit:`pc`,wert:(e,t)=>e.z[t]},{id:`ruwe`,titel:K(`eigenschaft.ruwe`),einheit:``,wert:(e,t)=>e.ruwe[t]},{id:`vertrauen`,titel:K(`panel.vertrauen`),einheit:``,wert:(e,t)=>e.fidelity[t]}],Gu=e=>Wu.find(t=>t.id===e);function Ku(e,t,n=2e4){let r=Math.max(1,Math.floor(e.anzahl/n)),i=[];for(let n=0;n<e.anzahl;n+=r){let r=t.wert(e,n);Number.isFinite(r)&&i.push(r)}if(!i.length)return{von:0,bis:1};i.sort((e,t)=>e-t);let a=i[Math.floor(i.length*.02)],o=i[Math.min(i.length-1,Math.floor(i.length*.98))];return o>a?{von:a,bis:o}:{von:a,bis:a+1}}function qu(e,t,n=!1){if(!Number.isFinite(e))return NaN;let r=n?(Math.log10(1+Math.max(0,e))-Math.log10(1+Math.max(0,t.von)))/(Math.log10(1+Math.max(0,t.bis))-Math.log10(1+Math.max(0,t.von))||1):(e-t.von)/(t.bis-t.von);return Math.min(1,Math.max(0,r))}var Ju=[.25,.27,.32];function Yu(e,t){let n=new Float32Array(e.anzahl*3),r=Gu(t),i=r?Ku(e,r):null;for(let t=0;t<e.anzahl;t++){let a;if(!r)a=zl(e.bp_rp[t]);else{let n=qu(r.wert(e,t),i,r.log);a=Number.isNaN(n)?Ju:Vl(n)}n.set(a,t*3)}return{farben:n,bereich:i}}function Xu(e){return Number.isFinite(e)?Math.min(6,Math.max(.7,10**(-.12*(e-10)))):1}function Zu(e,t){let n=new Float32Array(e.anzahl),r=Gu(t),i=r?Ku(e,r):null;for(let a=0;a<e.anzahl;a++)if(r){let t=qu(r.wert(e,a),i,r.log);n[a]=Number.isNaN(t)?.7:.7+4.3*t*t}else n[a]=t===`gleich`?1.6:Xu(e.abs_g[a]);return n}var Qu={infrarot:`infrarot_ueberschuss`,unsichtbare_begleiter:`unsichtbare_begleiter`,schnelllaeufer:`schnelllaeufer`,hr_sonderlinge:`hr_sonderlinge`},$u={infrarot:`mag`,unsichtbare_begleiter:`RUWE`,schnelllaeufer:`km/s`,hr_sonderlinge:`mag`},ed=e=>e==null?`–`:`${Y(100*e)} %`;function td(e,t){if(!e||!e.empfindlichkeit&&!e.goldstandard&&!e.gruppensuche)return``;let n=[`<p class="kleingedruckt">${K(`guete.einleitung`)}</p>`],r=e.empfindlichkeit;if(r){n.push(`<p class="kleingedruckt">${K(`guete.stichprobe`,{n:Y(r.sterne),k:Y(r.anzahl_je_stufe)})}</p>`);for(let[e,i]of Object.entries(r.arten)){let r=t(Qu[e]??e),a=i.schwelle_50===null?K(`guete.nieErreicht`):`${J(i.schwelle_50,e===`schnelllaeufer`?0:2)} ${$u[e]??``}`;n.push(`<div class="guete-detektor"><b>${X(r)}</b>
        <div class="kleingedruckt">${K(`guete.zeile`,{grund:J(100*i.grundrate,2),schwelle:a})}</div>
        ${i.karte?nd(i.karte,$u[e]??``):``}</div>`)}}let i=e.goldstandard;if(i){let e=Object.entries(i.zusammenfassung).map(([e,n])=>`${X(t(e))}: ${K(`guete.goldZeile`,{gefunden:Y(n.gefunden),geprueft:Y(n.geprueft),fehl:Y(n.fehlalarme),gegen:Y(n.gegenproben)})}`);n.push(`<div class="guete-detektor"><b>${K(`guete.gold`)}</b><div class="kleingedruckt">${e.join(`<br>`)}</div>`+(i.bahnloesungen?.geprueft?`<div class="kleingedruckt">${K(i.bahnloesungen.unabhaengig===!1?`guete.bahnenEigene`:`guete.bahnen`,{gefunden:Y(i.bahnloesungen.gefunden),geprueft:Y(i.bahnloesungen.geprueft),q:ed(i.bahnloesungen.quote),ueber:Y(i.bahnloesungen.ueber_hauptreihe)})}</div>`:``)+(i.hipparcos_gaia?.geprueft?`<div class="kleingedruckt">${K(`guete.pma`,{auch:Y(i.hipparcos_gaia.auch_ruwe),geprueft:Y(i.hipparcos_gaia.geprueft),q:ed(i.hipparcos_gaia.quote)})}</div>`:``)+`</div>`)}let a=e.gruppensuche;if(a&&a.haufen){let e=Object.entries(a.nach_entfernung_pc??{}).map(([e,t])=>`${X(e)} pc: ${ed(t.quote)} (${Y(t.anzahl)})`);n.push(`<div class="guete-detektor"><b>${K(`guete.gruppen`)}</b><div class="kleingedruckt">${K(`guete.gruppenZeile`,{gefunden:Y(a.gefunden),n:Y(a.haufen)})}<br>${e.join(` · `)}</div></div>`)}return n.join(``)}function nd(e,t){if(!e)return``;let n=`<tr><th>pc</th>${e.spalten.map(e=>`<th>${X(e)}</th>`).join(``)}</tr>`,r=e.zeilen.map((t,n)=>`<tr><th>${X(t)}</th>${e.quote[n].map((t,r)=>{let i=e.anzahl[n][r];return`<td style="background:${t===null?`transparent`:`rgba(79,209,139,${(.15+.6*t).toFixed(2)})`}" title="${i??0} ${K(`guete.testfaelle`)}">${t===null||!i?`–`:Y(100*t)}</td>`}).join(``)}</tr>`).join(``);return`<details class="guete-karte"><summary>${K(`guete.karte`,{s:J(e.staerke,2),e:t})}</summary>
    <table>${n}${r}</table></details>`}function rd(e){let t=X(K(`allgemein.erklaerung`));return`<button type="button" class="info-knopf" aria-expanded="false" aria-label="${t}" title="${t}"${e?` data-info-ziel="${e}"`:``}>i</button>`}function id(){document.addEventListener(`click`,e=>{let t=e.target.closest(`.info-knopf`);if(!t)return;e.preventDefault(),e.stopPropagation();let n=t.dataset.infoZiel?document.getElementById(t.dataset.infoZiel):null,r=n?(n.hidden=!n.hidden,!n.hidden):t.closest(`.ebene`).classList.toggle(`info-auf`);t.setAttribute(`aria-expanded`,String(r))},!0)}function ad(e,t){let n=q(`#legende`),r=Gu(e);if(!r||!t){n.innerHTML=`<div class="balken" style="background:linear-gradient(90deg,#9bb0ff,#fff,#ffd27a,#ff8a3c,#ff5a3a)"></div><div class="achse"><span>${K(`legende.heiss`)}</span><span>${K(`legende.kuehl`)}</span></div>`;return}let i=Array.from({length:6},(e,t)=>{let[n,r,i]=Vl(t/5);return`rgb(${n*255},${r*255},${i*255})`}),a=Math.abs(t.bis)>=100?0:2;n.innerHTML=`<div class="balken" style="background:linear-gradient(90deg,${i.join(`,`)})"></div>
    <div class="achse"><span>${J(t.von,a)} ${r.einheit}</span><span>${r.log?K(`legende.log`):``}</span><span>${J(t.bis,a)} ${r.einheit}</span></div>
    <p class="kleingedruckt">${X(r.titel)} · ${K(`legende.unbekannt`)}</p>`}function od(e,t,n,r,i,a=!1){let o=e=>{let n=0;for(let r=0;r<t.anzahl;r++)t.flags[r]&e&&n++;return n},s=(()=>{let e=0;for(let n=0;n<t.anzahl;n++){let r=t.flags[n]&15;r&r-1&&e++}return e})(),c=[...Xl.map(([t,n])=>({id:t,titel:e.detektoren[t].titel,farbe:Hl[t],anzahl:o(n),info:e.detektoren[t].natuerlich})),...a?[{id:`argus`,titel:K(`argus.ebene`),farbe:Gl,anzahl:t.argus.reduce((e,t)=>e+ +!!t,0),info:K(`argus.ebeneInfo`)}]:[],{id:`planeten`,titel:K(`ebenen.planeten`),farbe:Ul,anzahl:n,info:K(`ebenen.planetenInfo`)}];q(`#ebenen-liste`).innerHTML=c.map(e=>`
    <div class="ebene ${r.has(e.id)?``:`aus`}" data-ebene="${e.id}">
      <span class="farbpunkt" style="color:${e.farbe}"></span><span>${X(e.titel)}</span>
      <span class="anzahl">${Y(e.anzahl)}</span>${rd()}
      <label class="schalter"><input type="checkbox" ${r.has(e.id)?`checked`:``}/><span></span></label>
      <div class="ebene-info">${e.id===`argus`?``:K(`ebenen.natuerlichMeist`)} ${X(e.info)}</div>
    </div>`).join(``)+`<div class="ebene" style="cursor:default"><span class="farbpunkt" style="color:${Wl}"></span><span>${K(`ebenen.mehrfach`)}</span><span class="anzahl">${Y(s)}</span>${rd()}<span></span>
       <div class="ebene-info">${K(`ebenen.mehrfachInfo`)}</div></div><div class="ebene" style="cursor:default"><span class="farbpunkt" style="color:#8f8780"></span><span>${K(`ebenen.unzuverlaessig`)}</span><span class="anzahl">${Y(o(16))}</span>${rd()}<span></span>
       <div class="ebene-info">${K(`ebenen.unzuverlaessigInfo`)}</div></div><div id="ebenen-guete"></div>`,vu.validierung().then(t=>{let n=document.querySelector(`#ebenen-guete`),r=td(t,t=>e.detektoren[t]?.titel??t);n&&r&&(n.innerHTML=`<details class="erweitert"><summary>${K(`guete.titel`)}</summary>${r}</details>`)}).catch(()=>{}),Su(`[data-ebene]`).forEach(e=>e.addEventListener(`click`,t=>{t.preventDefault();let n=e.dataset.ebene;r.has(n)?r.delete(n):r.add(n),e.classList.toggle(`aus`,!r.has(n)),e.querySelector(`input`).checked=r.has(n),i()}))}function sd(e,t){let n=q(`#anmeldung`),r=q(`#a-passwort`),i=q(`#a-auge`);function a(e){q(`#anmelde-knopf`).classList.toggle(`angemeldet`,e.angemeldet),q(`#anmelde-text`).textContent=e.angemeldet?e.benutzer??K(`anm.angemeldet`):K(`kopf.anmelden`),q(`#anmelde-zustand`).innerHTML=e.angemeldet?K(`anm.angemeldetAls`,{benutzer:X(e.benutzer)}):e.fehler?`<span style="color:var(--rot)">${X(e.fehler)}</span>`:e.datei_vorhanden?K(`anm.gespeichert`):K(`anm.anonym`),q(`#anmelde-felder`).classList.toggle(`versteckt`,e.angemeldet),q(`#a-ab`).classList.toggle(`versteckt`,!e.angemeldet&&!e.datei_vorhanden)}async function o(){try{a(await bu.status())}catch{}}q(`#anmelde-knopf`).addEventListener(`click`,()=>{n.classList.remove(`versteckt`),q(`#a-meldung`).textContent=``,o(),setTimeout(()=>q(`#a-benutzer`).focus(),50)}),n.addEventListener(`click`,e=>{(e.target===n||e.target.closest(`[data-schliessen]`))&&n.classList.add(`versteckt`)}),i.addEventListener(`click`,()=>{let e=r.type===`password`;r.type=e?`text`:`password`,i.classList.toggle(`an`,e)}),q(`#anmelde-formular`).addEventListener(`submit`,async n=>{n.preventDefault();let o=q(`#a-los`);o.disabled=!0,o.textContent=K(`anm.pruefe`),q(`#a-meldung`).textContent=``;try{let n=await bu.anmelden(q(`#a-benutzer`).value,r.value);r.value=``,r.type=`password`,i.classList.remove(`an`),a(n),t(n.meldung??K(`anm.angemeldetPunkt`)),e()}catch(e){q(`#a-meldung`).innerHTML=`<span style="color:var(--rot)">${X(e.message)}</span>`}finally{o.disabled=!1,o.textContent=K(`anm.los`)}}),q(`#a-ab`).addEventListener(`click`,async()=>{a(await bu.abmelden()),t(K(`anm.abgemeldet`)),e()}),o()}var cd=315576e8/(0x582a77b4e160/Math.PI);function ld(e,t){if(!e.length||t<e[0][0]||t>e[e.length-1][0])return null;let n=0,r=e.length-1;for(;r-n>1;){let i=n+r>>1;e[i][0]<=t?n=i:r=i}let i=e[n],a=e[r],o=a[0]>i[0]?(t-i[0])/(a[0]-i[0]):0;return{x:i[1]+o*(a[1]-i[1]),y:i[2]+o*(a[2]-i[2]),z:i[3]+o*(a[3]-i[3])}}var ud=.5,dd=.1786178958448091,fd=-.2123418310626054,pd=-.0662645826698185;function md(e){let t=new DataView(e).getUint32(0,!0),n=JSON.parse(new TextDecoder().decode(new Uint8Array(e,4,t))),r=new Float32Array(e,4+t);if(r.length!==n.nr*n.nz*2)throw Error(`Kraftfeld: ${r.length} Werte statt ${n.nr*n.nz*2}`);return{nr:n.nr,nz:n.nz,skalaR:n.skala_r,skalaZ:n.skala_z,maxPc:n.max_pc,r0:n.r0_pc,v0:n.v0_kms,werte:r}}function hd(e,t){let n=Math.hypot(e.r0,t.hoehePc),[r,i,a]=t.pekuliarKms;return{abstand:n,cos:e.r0/n,sin:t.hoehePc/n,sonne:[-r,e.v0+i,a]}}function gd(e,t,n,r,i,a,o,s,c,l,u){let d=cd,f=e.abstand-t,p=-(i||0),m=o||0;s[c]=e.cos*f-e.sin*r,s[c+1]=n,s[c+2]=e.sin*f+e.cos*r,l[u]=(e.cos*p-e.sin*m+e.sonne[0])*d,l[u+1]=((a||0)+e.sonne[1])*d,l[u+2]=(e.sin*p+e.cos*m+e.sonne[2])*d}function _d(e,t,n,r,i,a,o,s){let c=new Float64Array(6);return gd(hd(e,t),n,r,i,a,o,s,c,0,c,3),c}function vd(e,t,n){let r=hd(e,t);return{x:r.abstand-(r.cos*n[0]+r.sin*n[2]),y:n[1],z:-r.sin*n[0]+r.cos*n[2]}}function yd(e,t){t[0]=-e*(e-1)*(e-2)/6,t[1]=(e+1)*(e-1)*(e-2)/2,t[2]=-(e+1)*e*(e-2)/2,t[3]=(e+1)*e*(e-1)/6}var bd=new Float64Array(4),xd=new Float64Array(4);function Sd(e,t,n,r,i){let a=Math.hypot(t,n,r),o=a>e.maxPc?e.maxPc/a:1,s=Math.hypot(t,n),c=Math.min(Math.asinh(s*o/e.skalaR)/Math.asinh(e.maxPc/e.skalaR)*(e.nr-1),e.nr-1.001),l=Math.min(Math.asinh(Math.abs(r)*o/e.skalaZ)/Math.asinh(e.maxPc/e.skalaZ)*(e.nz-1),e.nz-1.001),u=Math.floor(c),d=Math.floor(l),f=e.werte;yd(c-u,bd),yd(l-d,xd);let p=0,m=0;for(let t=0;t<4;t++){let n=d+t-1,r=Math.min(Math.abs(n),e.nz-1);for(let i=0;i<4;i++){let a=u+i-1,o=2*(r*e.nr+Math.min(Math.abs(a),e.nr-1)),s=bd[i]*xd[t];p+=(a<0?-s:s)*f[o],m+=(n<0?-s:s)*f[o+1]}}let h=p*o*o/Math.max(s,1e-6);i[0]=h*t,i[1]=h*n,i[2]=m*o*o*Math.sign(r)}function Cd(e,t,n,r){let i=new Float64Array(3),a=e=>{t[0]+=e*t[3],t[1]+=e*t[4],t[2]+=e*t[5]},o=n=>{Sd(e,t[0],t[1],t[2],i),t[3]+=n*i[0],t[4]+=n*i[1],t[5]+=n*i[2]},s=(1-2*fd)*n/2,c=fd*n;for(let e=0;e<r;e++)a(dd*n),o(s),a(pd*n),o(c),a(.7752933736500187*n),o(c),a(pd*n),o(s),a(dd*n);return t}var wd=class{feld;sonne;k=0;q;hilfe=new Float64Array(6);constructor(e,t,n){this.feld=e,this.sonne=t,this.q=n.slice()}ort(e){let t=Math.trunc(e/ud);t!==this.k&&(Cd(this.feld,this.q,Math.sign(t-this.k)*ud,Math.abs(t-this.k)),this.k=t),this.hilfe.set(this.q);let n=e-t*ud;return n&&Cd(this.feld,this.hilfe,n,1),vd(this.feld,this.sonne,this.hilfe)}},Td=`/assets/kraftfeld-DJNEtZcG.bin`;function Ed(e,t){return t?5e3:e?2e3:15e3}var Dd={"zu lichtschwach":`wert.zuLichtschwach`,"zu hell":`wert.zuHell`,"Weißer-Zwerg-Bereich":`wert.wzBereich`,"unter jeder Hauptreihe":`wert.unterHauptreihe`,"extrem schnell":`wert.extremSchnell`,"Halo-Stern":`wert.haloStern`},Od={apogee_dr17:`APOGEE DR17`,galah_dr3:`GALAH DR3`},kd=e=>Dd[String(e)]?K(Dd[String(e)]):String(e??``);function Ad(e){return e.replace(/^NAME\s+/,``).replace(/^V\*\s+/,``).replace(/^\*\*?\s+/,``).replace(/\s+/g,` `).trim()}function Z(e,t,n=``){return`<div class="wert-kachel"><div class="k">${X(e)}</div><div class="v">${t}${n?` <small>${X(n)}</small>`:``}</div></div>`}function jd(e){let t=e.werte;switch(e.detektor){case`infrarot_ueberschuss`:case`infrarot_offen`:return`${J(t.staerke_sigma,1)} σ`;case`unsichtbare_begleiter`:return t.gaia_bahn&&typeof t.ruwe!=`number`?K(`treffer.gaiaBahnKurz`):`RUWE ${J(t.ruwe,2)}`;case`schnelllaeufer`:return`${Y(t.v_lsr_kms??t.v_tan_kms)} km/s`;case`hr_sonderlinge`:return t.nachbarn_im_diagramm!==null&&t.nachbarn_im_diagramm!==void 0?`${K(`treffer.nachbarn`,{n:Y(t.nachbarn_im_diagramm)})} ${t.richtung===`zu lichtschwach`?`↓`:t.richtung===`zu hell`?`↑`:``}`:`${J(t.hr_z,1)} σ ${t.richtung===`zu lichtschwach`?`↓`:`↑`}`;default:return``}}var Md={planet:`begleiter.planet`,brauner_zwerg:`begleiter.brauner_zwerg`,stern:`begleiter.stern`,paar:`begleiter.paar`,dunkel:`begleiter.dunkel`,kompakt:`begleiter.kompakt`},Nd={zwergenpaar:`treffer.hrPaar`,farbe_normal:`treffer.hrFarbeNormal`,ohne_ks:`treffer.hrOhneKs`};function Pd(e){if(typeof e.nss_typ!=`string`||!e.nss_typ)return``;let t=t=>typeof e[t]==`number`?e[t]:null,n=(e,t)=>e!==null&&t!==null?` <small>(${J(e,2)}–${J(t,2)})</small>`:``,r=t(`nss_periode`),i=t(`nss_beschleunigung`),a=t(`m1`),o=t(`m2`),s=t(`m2_lo`);return`<div class="abschnitt"><h3>${K(`doppel.titel`)}</h3><div class="werte">
      ${r===null?``:Z(K(`doppel.umlauf`),r>730?J(r/365.25,2):J(r,r<10?3:1),K(r>730?`einheit.jahre`:`einheit.tage`))}
      ${t(`nss_exzentrizitaet`)===null?``:Z(K(`doppel.exzentrizitaet`),J(e.nss_exzentrizitaet,2),K(`doppel.kreis`))}
      ${i===null?``:Z(K(`doppel.beschleunigung`),J(i,2),`mas/a²`)}
      ${a===null?``:Z(K(`doppel.m1`),J(a,2)+n(t(`m1_lo`),t(`m1_hi`)),`M☉`)}
      ${o!==null||s!==null?Z(K(`doppel.m2`),o===null?J(s,2):J(o,2)+n(s,t(`m2_hi`)),o===null?K(`doppel.mindestmasse`):`M☉`):``}
    </div><p class="kleingedruckt">${X(e.nss_typ)} · ${K(`doppel.signifikanz`,{n:J(e.nss_signifikanz,0)})}${r===null?` · ${K(`doppel.langeBahn`)}`:``}</p></div>`}var Fd={infrarot_ueberschuss:`p_infrarot`,infrarot_offen:`p_infrarot`,schnelllaeufer:`p_schnell`,hr_sonderlinge:`p_hr`},Id={infrarot_ueberschuss:`fdr_infrarot`,infrarot_offen:`fdr_infrarot`,unsichtbare_begleiter:`fdr_ruwe`},Ld={infrarot_ueberschuss:`q_infrarot`,infrarot_offen:`q_infrarot`,unsichtbare_begleiter:`q_ruwe`};function Rd(e){let t=t=>typeof e[t]==`number`?e[t]:null,n=t(`p_hintergrund`),r=t(`hintergrund_faelle`),i=t(`hintergrund_treffer`),a=t(`wise_versatz_rang`),o=t(`b`),s=[];return n!==null&&r!==null&&i!==null&&(s.push(K(`treffer.hintergrund`,{mag:J(t(`ueberschuss_mag`),2),p:Hd(n),faelle:r<10?J(r,1):Y(r),treffer:Y(i)})),o!==null&&Math.abs(o)<10&&s.push(K(`treffer.hintergrundEbene`))),a!==null&&a<.05&&s.push(K(`treffer.versatz`,{p:a<.01?K(`treffer.unter1`):K(`treffer.nurProzent`,{p:Y(100*a)})})),s.join(` · `)}var zd=e=>e.detektor===`infrarot_ueberschuss`||e.detektor===`infrarot_offen`,Bd={nachbar:`vorbehalt.nachbar`,bild:`vorbehalt.bild`,unter_nachweisgrenze:`vorbehalt.nachweisgrenze`,fremdes_licht:`vorbehalt.fremdesLicht`};function Vd(e){let t=Ud(e),n=e.werte[Fd[e.detektor]??``],r=[t];typeof n==`number`&&r.push(K(`treffer.sicherheit`,{p:Tu(n)}));let i=e.werte.ks_w3_ueber_photosphaere;zd(e)&&typeof i==`number`&&r.push(K(e.werte.photosphaere_bestaetigt?`treffer.photosphaereJa`:`treffer.photosphaereNein`,{m:J(i,2)})),zd(e)&&r.push(Rd(e.werte)),zd(e)&&typeof e.werte.p_fremd==`number`&&r.push(K(`treffer.fremd`,{p:Tu(e.werte.p_fremd)}));let a=e.werte[Id[e.detektor]??``],o=e.werte[Ld[e.detektor]??``];typeof a==`number`&&r.push(K(`treffer.fehlalarm`,{p:Tu(a),q:Tu(typeof o==`number`?o:a)})),e.detektor===`unsichtbare_begleiter`&&typeof e.werte.wackel_ae==`number`&&r.push(K(`treffer.wackeln`,{mas:J(e.werte.wackel_mas,2),ae:J(e.werte.wackel_ae,2)}));let s=e.werte.pma_snr;e.detektor===`unsichtbare_begleiter`&&typeof s==`number`&&r.push(K(s>3?`treffer.pmaJa`:`treffer.pmaNein`,{snr:J(s,1)}));let c=e.werte.q_gesamt,l=e.werte.p_kombiniert;return typeof c==`number`&&r.push(K(`treffer.qGesamt`,{q:Hd(c)})),typeof l==`number`&&r.push(K(`treffer.pKombiniert`,{p:l<1e-4?l.toExponential(1):J(l,4)})),r.filter(Boolean).join(` · `)}function Hd(e){return e<.001?`${(100*e).toExponential(1)} %`:`${J(100*e,1)} %`}function Ud(e){let t=e.werte;if(zd(e)){let e=[];return typeof t.ir_vorbehalt==`string`&&t.ir_vorbehalt in Bd&&e.push(K(Bd[t.ir_vorbehalt])),t.z_ks_w3!==null&&t.z_ks_w3!==void 0&&e.push(`Ks−W3 = ${J(t.ks_w3)} mag (${J(t.z_ks_w3,1)} σ)`),t.z_ks_w4!==null&&t.z_ks_w4!==void 0&&e.push(`Ks−W4 = ${J(t.ks_w4)} mag (${J(t.z_ks_w4,1)} σ)`),t.z_w1_w3!==null&&t.z_w1_w3!==void 0&&e.push(`W1−W3 = ${J(t.w1_w3)} mag (${J(t.z_w1_w3,1)} σ)`),t.z_w1_w4!==null&&t.z_w1_w4!==void 0&&e.push(`W1−W4 = ${J(t.w1_w4)} mag (${J(t.z_w1_w4,1)} σ)`),t.ir_basis&&e.push(K(`treffer.irBasis`,{basis:X(t.ir_basis)})),e.push(K(t.auf_hauptreihe?`treffer.aufHauptreihe`:`treffer.nichtHauptreihe`)),e.join(` · `)}if(e.detektor===`schnelllaeufer`)return K(t.v_lsr_3d?`treffer.schnell3d`:`treffer.schnellQuer`,{kategorie:X(kd(t.kategorie))});if(e.detektor===`unsichtbare_begleiter`&&t.ruwe_schwelle){let e=[t.gaia_bahn?K(`treffer.gaiaBahn`):K(`treffer.ruweSchwelle`,{s:J(t.ruwe_schwelle,2)})];return typeof t.hoehe_ueber_hauptreihe==`number`&&e.push(K(`treffer.ruweHoehe`,{h:J(t.hoehe_ueber_hauptreihe,2)})),typeof t.begleiter_art==`string`&&t.begleiter_art in Md&&e.push(K(Md[t.begleiter_art])+(typeof t.begleiter_falsch==`number`?K(`begleiter.falsch`,{p:Tu(t.begleiter_falsch)}):``)),e.join(` · `)}if(e.detektor===`hr_sonderlinge`){let e=[];return(t.hr_grund===`verdunkelt`||t.hr_grund===`beides`)&&typeof t.unter_hauptreihe_mag==`number`&&e.push(K(`treffer.hrVerdunkelt`,{m:J(t.unter_hauptreihe_mag,2),s:J(t.verdunkelt_sigma,1),mh:J(t.min_metall,1)})),typeof t.hr_erklaerung==`string`&&t.hr_erklaerung in Nd&&e.push(K(Nd[t.hr_erklaerung],{m:J(t.ks_abweichung_mag,2)})),t.hr_grund===`rand`&&e.push(K(`treffer.hrRand`)),t.hr_grund!==`verdunkelt`&&e.push(t.nachbarn_im_diagramm!==null&&t.nachbarn_im_diagramm!==void 0?K(`treffer.hrDichte`,{richtung:X(kd(t.richtung)),n:Y(t.nachbarn_im_diagramm)}):K(`treffer.hrSigma`,{richtung:X(kd(t.richtung))})),e.join(` · `)}return``}function Wd(e){return e===void 0?``:e===null?`<div class="abschnitt"><h3>${K(`tess.titel`)}</h3><p class="kleingedruckt">${K(`tess.laedt`)}</p></div>`:e.length?`<div class="abschnitt"><h3>${K(`tess.titel`)}</h3>${e.map(e=>`
    <div class="treffer-karte" style="color:${e.status===`FP`||e.status===`FA`?`var(--text-3)`:Ul}">
      <div class="t">TOI-${X(e.toi)}<span class="mono">${X(e.status||`?`)}</span></div>
      <p>${e.demo?`<b>${K(`tess.demo`)}</b> · `:``}${X(e.status_text)}${e.periode_tage===null?``:` · ${K(`tess.umlauf`,{n:J(e.periode_tage,2)})}`}${e.radius_erde===null?``:` · ${K(`tess.erdradien`,{n:J(e.radius_erde,1)})}`}${e.temperatur_k===null?``:` · ~${Y(e.temperatur_k)} K`}</p>
      <p class="mono" style="font-size:11.5px">${K(`tess.abgleich`,{n:J(e.abstand_bogensek,2)})}${e.tic?` · <a href="https://exofop.ipac.caltech.edu/tess/target.php?id=${e.tic}" target="_blank" rel="noopener">ExoFOP TIC ${e.tic}</a>`:``}</p>
    </div>`).join(``)}</div>`:``}function Gd(e,t,n,r){let i=t.werte,a=i.tess,o=i.distanz_pc,s=[...t.treffer.map(e=>`<span style="color:${Hl[e.detektor]}">${X(e.titel)}</span>`),t.planeten.length?`<span style="color:${Ul}">${K(t.planeten.length>1?`tooltip.planeten`:`tooltip.planet`,{n:t.planeten.length})}</span>`:``,i.ist_weisser_zwerg?`<span style="color:#cfd8ff">${K(`panel.weisserZwerg`)}</span>`:``,i.unzuverlaessig?`<span style="color:#b0a79e">${K(`panel.unzuverlaessig`)}</span>`:``,a?.some(e=>e.status!==`FP`&&e.status!==`FA`)?`<span style="color:${Ul}">${K(`panel.tessKandidat`)}</span>`:``].join(``),c=i.radial_velocity;return e.innerHTML=`
    <div class="kopfbereich">
      <button class="mini" data-aktion="schliessen" title="${K(`panel.schliessen`)}">✕</button>
      <div class="objekt-art" id="p-art">${t.demo?K(`panel.demoStern`):i.ist_weisser_zwerg?K(`panel.weisserZwerg`):K(`panel.stern`)}</div>
      <div class="objekt-name" id="p-name">${X(n)}</div>
      <div class="objekt-id">Gaia ${X(t.release.toUpperCase())} ${X(i.source_id)}
        <button class="mini" data-aktion="kopieren" title="${K(`panel.idKopieren`)}">⧉</button>
        <button class="mini" data-aktion="fliegen" title="${K(`panel.hinfliegen`)}">◎</button></div>
      <div class="abzeichen">${s}</div>
    </div>
    <div class="detail-inhalt">
      ${t.treffer.length?`<div class="abschnitt"><h3>${K(`panel.auffaelligkeiten`)}</h3>${t.treffer.map(e=>`
        <div class="treffer-karte" style="color:${Hl[e.detektor]}">
          <div class="t">${X(e.titel)}<span class="mono">${jd(e)}</span></div>
          <p>${X(e.bedeutung)}</p>
          ${Vd(e)?`<p class="mono" style="font-size:11.5px">${Vd(e)}</p>`:``}
          <p><b>${K(`panel.natuerlich`)}</b> ${X(e.natuerlich)}</p>
        </div>`).join(``)}</div>`:``}

      <div class="abschnitt ohne-statisch" id="p-argus"></div>

      <div class="abschnitt" id="p-pruefung"></div>

      <div class="abschnitt" id="p-mitbeweger"></div>

      <div class="abschnitt" id="p-gruppen"></div>

      ${Pd(i)}
      ${t.demo?``:`<div class="abschnitt ohne-statisch" id="p-lichtkurve"></div>`}
      <div class="abschnitt" id="p-bahn"></div>

      ${t.planeten.length?`<div class="abschnitt"><h3>${K(`panel.planeten`)}</h3>${t.planeten.map((e,t)=>`
        <div class="planet-zeile" data-planet="${t}" style="color:${ql(e.pl_eqt)}">
          <span class="kugel"></span><span style="color:var(--text)">${X(e.pl_name)}</span>
          <span class="neben">${e.pl_orbsmax===null?``:`${J(e.pl_orbsmax,3)} ${K(`einheit.ae`)}`}</span>
        </div>`).join(``)}</div>`:``}

      ${i.unzuverlaessig?`<div class="hinweis">${K(`panel.nichtTrauen`,{v:J(i.fidelity,2)})}</div>`:``}

      ${Wd(a)}

      <div class="abschnitt"><h3>${K(`panel.position`)}</h3><div class="werte">
        ${i.distanz_quelle===`bailer_jones`?Z(K(`panel.entfernungGeschaetzt`),Y(o),`pc · ${Y(i.distanz_lo)}–${Y(i.distanz_hi)}`):Z(K(`panel.entfernung`),J(o,2),`pc · ${J(o*Eu,1)} ${K(`einheit.lj`)}`)}
        ${Z(K(`panel.parallaxe`),J(i.parallax,3),`mas · S/N ${Y(i.parallax_over_error)}`)}
        ${Z(K(`panel.lb`),`${J(i.l,2)}° / ${J(i.b,2)}°`)}
        ${Z(`RA / Dec`,`${J(i.ra,4)}° / ${J(i.dec,4)}°`)}
        ${Z(K(`panel.vQuer`),J(i.v_tan_kms,1),`km/s`)}
        ${i.rv_quelle===`gaia_verworfen`?Z(K(`panel.vRadial`),K(`panel.rvVerworfen`),K(`panel.rvVerworfenWert`,{v:J(i.rv_gaia,0),p:Tu(Number(i.rv_fehlmessung))})):Z(K(`panel.vRadial`),c===null?K(`panel.unbekannt`):J(c,1),c===null?``:`km/s${(e=>e&&e!==`gaia`?` · ${Od[e]??e}`:``)(i.rv_quelle)}`)}
        ${Z(`RUWE`,J(i.ruwe,2),typeof i.ruwe==`number`?i.ruwe>1.4?K(`panel.auffaellig`):K(`panel.normal`):i.nss_typ?K(`panel.ruweDoppelstern`):``)}
        ${typeof i.fidelity==`number`?Z(K(`panel.vertrauen`),J(i.fidelity,2),i.unzuverlaessig?K(`panel.unzuverlaessigKurz`):K(`panel.solide`)):``}
        ${Z(K(`panel.hrAbweichung`),i.hr_z===null?`–`:J(i.hr_z,1),i.hr_z===null?``:`σ`)}
      </div></div>

      <div class="abschnitt"><h3>${K(`panel.helligkeit`)}</h3><div class="werte">
        ${Z(K(`panel.gScheinbar`),J(i.phot_g_mean_mag,2),`mag`)}
        ${Z(K(`panel.mgAbsolut`),J(i.abs_g,2),`mag`)}
        ${Z(`BP − RP`,J(i.bp_rp,3),`mag`)}
        ${Z(`WISE W1 / W2`,`${J(i.w1mpro,2)} / ${J(i.w2mpro,2)}`)}
        ${Z(`WISE W3 / W4`,`${J(i.w3mpro,2)} / ${J(i.w4mpro,2)}`)}
        ${Z(K(`panel.wiseQualitaet`),X(i.ph_qual??`–`),X(i.cc_flags??``))}
        ${Z(`2MASS J / H`,`${J(i.j_m,2)} / ${J(i.h_m,2)}`,`mag`)}
        ${Z(`2MASS Ks`,J(i.ks_m,2),i.ks_m!==null&&i.ks_m!==void 0&&i.w3mpro!==null?`Ks−W3 = ${J(i.ks_m-i.w3mpro,2)}`:`mag`)}
      </div></div>

      ${i.distanz_quelle===`bailer_jones`?`<div class="hinweis">${K(`panel.bjHinweis`)}</div>`:``}

      <div class="abschnitt" id="p-live"><h3>${K(`panel.live`)}</h3><div class="lade-text">${K(`panel.liveLaedt`)}</div></div>

      <div class="abschnitt"><h3>${K(`panel.weiterPruefen`)}</h3><div class="verweise">
        ${Object.entries(t.links).map(([e,t])=>`<a href="${X(t)}" target="_blank" rel="noopener">${X(e)}</a>`).join(``)}
      </div></div>
    </div>`,e.querySelector(`[data-aktion="schliessen"]`).addEventListener(`click`,r.schliessen),e.querySelector(`[data-aktion="fliegen"]`).addEventListener(`click`,r.fliegen),e.querySelector(`[data-aktion="kopieren"]`).addEventListener(`click`,()=>navigator.clipboard?.writeText(String(i.source_id))),e.querySelectorAll(`[data-planet]`).forEach(e=>e.addEventListener(`click`,()=>r.planet(t.planeten[Number(e.dataset.planet)]))),n=>{let r=e.querySelector(`#p-live`);if(!r||n===`laedt`)return;if(n instanceof Error){r.innerHTML=`<h3>${K(`panel.live`)}</h3><div class="hinweis">${K(`panel.nichtErreichbar`,{fehler:X(n.message)})}</div>`;return}if(n.hinweis){r.innerHTML=`<h3>${K(`panel.live`)}</h3><div class="hinweis">${X(n.hinweis)}</div>`;return}let a=[`<h3>${K(`panel.live`)}</h3>`],o=n.simbad;if(o&&!o.unbekannt){let n=o.hauptname?Ad(o.hauptname):null;if(n){let r=e.querySelector(`#p-name`);r&&!t.planeten.length&&(r.textContent=n)}let r=e.querySelector(`#p-art`);r&&o.objekttyp_text&&(r.textContent=`${o.objekttyp_text}${o.spektraltyp?` · ${o.spektraltyp}`:``}`),a.push(`<div class="werte">
        ${Z(K(`panel.simbadTyp`),X(o.objekttyp_text??o.objekttyp??`–`),X(o.objekttyp??``))}
        ${Z(K(`panel.spektraltyp`),X(o.spektraltyp??`–`))}</div>`),o.namen?.length&&a.push(`<div class="namen" style="margin-top:8px">${o.namen.slice(0,14).map(e=>`<code>${X(e)}</code>`).join(` `)}${o.namen.length>14?` <span>+${o.namen.length-14}</span>`:``}</div>`)}else o?.unbekannt&&a.push(`<div class="hinweis">${K(`panel.simbadUnbekannt`)}</div>`);let s=n.gaia;if(s){let e=s.teff??s.teff_gspphot,t=s.logg??s.logg_gspphot,n=s.mh??s.mh_gspphot;a.push(`<div class="werte" style="margin-top:8px">
        ${Z(K(`panel.parallaxeFehler`),`${J(s.parallax,3)} ± ${J(s.parallax_error,3)}`,`mas`)}
        ${Z(K(`panel.temperatur`),e===null?`–`:Y(e),e===null?``:`K`)}
        ${Z(`log g / [M/H]`,`${J(t,2)} / ${J(n,2)}`)}
        ${Z(K(`panel.vRadialFehler`),`${J(s.radial_velocity,1)} ± ${J(s.radial_velocity_error,1)}`,`km/s`)}
      </div>
      <details class="erweitert" style="margin-top:8px"><summary>${K(`panel.alleSpalten`,{n:Object.values(s).filter(e=>e!==null).length})}</summary>
        <div class="namen">${Object.entries(s).filter(([,e])=>e!==null).map(([e,t])=>`<code>${X(e)}</code>${X(typeof t==`number`?Number.isInteger(t)?t:t.toPrecision(6):t)}`).join(`<br>`)}</div></details>`)}n.doppelstern?.length?a.push(Kd(n.doppelstern)):n.doppelstern&&i.ruwe>1.4&&a.push(`<p class="kleingedruckt" style="margin-top:8px">${K(`panel.keineBahn`)}</p>`);for(let[e,t]of Object.entries(n.fehler??{}))a.push(`<div class="hinweis">${X(e===`gaia`?K(`panel.gaiaArchiv`):e===`doppelstern`?K(`panel.doppelsternBahn`):`SIMBAD`)}: ${X(t.split(`
`).slice(0,3).join(` `))}</div>`);r.innerHTML=a.join(``)}}function Kd(e){let t=(e,t,n)=>e===null?`–`:`${J(e,2)}${t!==null&&n!==null?` <small>(${J(t,2)}–${J(n,2)})</small>`:``}`;return`<h3 style="margin-top:12px">${K(`doppel.titel`)}</h3>`+e.map(e=>{let n=e.m2_lower!==null&&e.m1!==null&&e.m2_lower>e.m1&&(e.fluxratio??0)<.1;return`<div class="treffer-karte" style="color:var(--signal)">
      <div class="t">${X(e.nss_solution_type)}<span class="mono">${e.significance===null?``:K(`doppel.signifikanz`,{n:J(e.significance,0)})}</span></div>
      <p>${X(e.typ_text)}</p>
      <div class="werte" style="margin-top:8px">
        ${Z(K(`doppel.umlauf`),e.period===null?`–`:J(e.period,e.period<10?3:1),e.period===null?``:`${K(`einheit.tage`)}${e.period_error===null?``:` ± ${J(e.period_error,2)}`}`)}
        ${Z(K(`doppel.exzentrizitaet`),J(e.eccentricity,3),K(`doppel.kreis`))}
        ${e.inclination===null?``:Z(K(`doppel.neigung`),J(e.inclination,1),`°`)}
        ${e.mass_ratio===null?``:Z(K(`doppel.massenverhaeltnis`),J(e.mass_ratio,2),`M₂/M₁`)}
        ${e.m1===null?``:Z(K(`doppel.m1`),t(e.m1,e.m1_lower,e.m1_upper),`M☉`)}
        ${e.m2!==null||e.m2_lower!==null?Z(K(`doppel.m2`),t(e.m2??e.m2_lower,e.m2_lower,e.m2_upper),e.m2===null?K(`doppel.mindestmasse`):`M☉`):``}
      </div>
      ${n?`<p>${K(`doppel.dunkel`)}</p>`:``}
    </div>`}).join(``)}function qd(e,t,n,r){let i=ql(t.pl_eqt),a=K(t.pl_rade===null?`planet.exo`:t.pl_rade<1.6?`planet.gestein`:t.pl_rade<4?`planet.superErde`:t.pl_rade<8?`planet.neptun`:`planet.gasriese`);e.innerHTML=`
    <div class="kopfbereich">
      <button class="mini" data-aktion="schliessen">✕</button>
      <button class="zurueck" data-aktion="zurueck">← ${X(n)}</button>
      <div class="objekt-art" style="color:${i}">${X(a)}</div>
      <div class="objekt-name">${X(t.pl_name)}</div>
      <div class="objekt-id">${K(`planet.entdeckt`,{jahr:X(t.disc_year??`?`)})} · ${X(t.discoverymethod??``)}</div>
    </div>
    <div class="detail-inhalt">
      <div class="abschnitt"><h3>${K(`planet.bahn`)}</h3><div class="werte">
        ${Z(K(`planet.halbachse`),J(t.pl_orbsmax,4),K(`einheit.ae`))}
        ${Z(K(`doppel.umlauf`),t.pl_orbper===null?`–`:t.pl_orbper>730?J(t.pl_orbper/365.25,2):J(t.pl_orbper,2),t.pl_orbper!==null&&t.pl_orbper>730?K(`einheit.jahre`):K(`einheit.tage`))}
        ${Z(K(`doppel.exzentrizitaet`),J(t.pl_orbeccen,3),t.pl_orbeccen!==null&&t.pl_orbeccen<.05?K(`planet.fastKreis`):``)}
        ${Z(K(`planet.abstandErde`),J(t.sy_dist,2),`pc`)}
      </div></div>
      <div class="abschnitt"><h3>${K(`planet.koerper`)}</h3><div class="werte">
        ${Z(K(`planet.radius`),J(t.pl_rade,2),K(`planet.erdradien`))}
        ${Z(K(`planet.masse`),J(t.pl_bmasse,2),K(`planet.erdmassen`))}
        ${Z(K(`planet.temperatur`),t.pl_eqt===null?`–`:Y(t.pl_eqt),t.pl_eqt===null?``:`K · ${Y((t.pl_eqt??0)-273.15)} °C`)}
        ${Z(K(`planet.dichte`),t.pl_rade&&t.pl_bmasse?J(5.51*t.pl_bmasse/t.pl_rade**3,2):`–`,t.pl_rade&&t.pl_bmasse?`g/cm³`:``)}
      </div></div>
      <div class="hinweis">${K(`planet.hinweis`)}</div>
      <div class="abschnitt"><h3>${K(`panel.weiterPruefen`)}</h3><div class="verweise">
        <a href="https://exoplanetarchive.ipac.caltech.edu/overview/${encodeURIComponent(t.hostname)}" target="_blank" rel="noopener">NASA Exoplanet Archive</a>
        <a href="https://exoplanet.eu/catalog/?query=${encodeURIComponent(t.pl_name)}" target="_blank" rel="noopener">exoplanet.eu</a>
      </div></div>
    </div>`,e.querySelector(`[data-aktion="schliessen"]`).addEventListener(`click`,r.schliessen),e.querySelector(`[data-aktion="zurueck"]`).addEventListener(`click`,()=>r.zurueck?.())}var Jd={Per:`arm.Per`,Loc:`arm.Loc`,LoS:`arm.LoS`,SgN:`arm.SgN`,SgF:`arm.SgF`,ScN:`arm.ScN`,ScF:`arm.ScF`,Nor:`arm.Nor`,Out:`arm.Out`,OSC:`arm.OSC`,"3kN":`arm.3kN`,"3kF":`arm.3kF`,CtN:`arm.CtN`,AqS:`arm.AqS`,CrN:`arm.CrN`,Con:`arm.Con`,GC:`arm.GC`,"???":`panel.unbekannt`},Yd=e=>Jd[String(e)]?K(Jd[String(e)]):String(e??`–`),Xd={o:`objekt.offenerHaufen`,m:`objekt.bewegungsgruppe`,g:`objekt.kugelsternhaufen`},Zd={sternhaufen:K(`objekt.sternhaufen`),kugelsternhaufen:K(`objekt.kugelsternhaufen`),maser:K(`objekt.maser`),pulsar:K(`objekt.pulsar`),planetensystem:K(`objekt.planetensystem`)},Qd={sternhaufen:`objekt.sternhaufenText`,kugelsternhaufen:`objekt.kugelText`,maser:`objekt.maserText`,pulsar:`objekt.pulsarText`,planetensystem:`objekt.planetensystemText`};function $d(e,t,n,r){let i=t.extra,a=[Z(K(`panel.entfernung`),t.distanz_pc>=1e3?J(t.distanz_pc/1e3,2):J(t.distanz_pc,1),`${t.distanz_pc>=1e3?`kpc`:`pc`} · ${Y(t.distanz_pc*Eu)} ${K(`einheit.lj`)}`),Z(K(`panel.lb`),`${J(t.l,2)}° / ${J(t.b,2)}°`)],o=t.l*Math.PI/180,s=t.b*Math.PI/180,c=t.distanz_pc*Math.cos(s)*Math.cos(o),l=t.distanz_pc*Math.cos(s)*Math.sin(o);a.push(Z(K(`objekt.abstandZentrum`),J(Math.hypot(c-n,l)/1e3,2),`kpc`)),a.push(Z(K(`objekt.hoehe`),Y(t.distanz_pc*Math.sin(s)),`pc`));let u=Zd[t.typ]??t.typ;if(t.typ===`sternhaufen`){if(u=Xd[String(i.Type)]?K(Xd[String(i.Type)]):u,a.push(Z(K(`objekt.mitglieder`),Y(i.N))),typeof i.logAge50==`number`){let e=10**i.logAge50;a.push(Z(K(`objekt.alter`),e>=1e9?J(e/1e9,2):Y(e/1e6),K(e>=1e9?`objekt.mrdJahre`:`objekt.mioJahre`)))}a.push(Z(K(`objekt.radius50`),J(i.r50pc,1),`pc`)),a.push(Z(K(`objekt.qualitaet`),J(i.CST,1),K(Number(i.CST)>=5?`objekt.zuverlaessig`:`objekt.unsicher`)))}else if(t.typ===`kugelsternhaufen`)i.Name&&a.push(Z(`Name`,X(i.Name))),a.push(Z(K(`objekt.metall`),J(i[`[Fe/H]`],2),Number(i[`[Fe/H]`])<-1?K(`objekt.metallarm`):``));else if(t.typ===`maser`)a.push(Z(K(`objekt.spiralarm`),X(Yd(i.Arm)))),a.push(Z(K(`objekt.parallaxeFehler`),J(i.e_plx,3),`mas`));else if(t.typ===`pulsar`){let e=Number(i.P0);e>0&&a.push(Z(K(`objekt.rotation`),e<.1?J(e*1e3,2):J(e,3),e<.1?K(`objekt.proSekunde`,{n:Y(1/e)}):K(`objekt.sekunden`))),i.Type&&a.push(Z(K(`objekt.art`),X(i.Type)))}else t.typ===`planetensystem`&&a.push(Z(K(`objekt.planeten`),Y(i.anzahl)));let d=t.typ===`planetensystem`&&Array.isArray(i.planeten)?`<div class="abschnitt"><h3>${K(`objekt.planeten`)}</h3><div class="namen">${i.planeten.map(e=>`<code>${X(e)}</code>`).join(` `)}</div></div>`:``,f=`https://simbad.cds.unistra.fr/simbad/sim-id?Ident=${encodeURIComponent(t.name)}`;e.innerHTML=`
    <div class="kopfbereich">
      <button class="mini" data-aktion="schliessen" title="${K(`panel.schliessen`)}">✕</button>
      <div class="objekt-art">${X(u)}</div>
      <div class="objekt-name">${X(t.name)}</div>
      <div class="objekt-id"><button class="mini" data-aktion="fliegen" title="${K(`panel.hinfliegen`)}">◎ ${K(`objekt.hinfliegen`)}</button></div>
    </div>
    <div class="detail-inhalt">
      <div class="hinweis">${Qd[t.typ]?X(K(Qd[t.typ])):``}</div>
      <div class="abschnitt"><h3>${K(`objekt.daten`)}</h3><div class="werte">${a.join(``)}</div></div>
      ${d}
      <div class="abschnitt"><h3>${K(`panel.weiterPruefen`)}</h3><div class="verweise">
        <a href="${f}" target="_blank" rel="noopener">SIMBAD</a>
        <a href="https://sky.esa.int/esasky/?target=${encodeURIComponent(t.name)}&hips=DSS2+color" target="_blank" rel="noopener">ESASky</a>
        ${t.typ===`planetensystem`?`<a href="https://exoplanetarchive.ipac.caltech.edu/overview/${encodeURIComponent(t.name)}" target="_blank" rel="noopener">NASA Exoplanet Archive</a>`:``}
      </div></div>
    </div>`,e.querySelector(`[data-aktion="schliessen"]`).addEventListener(`click`,r.schliessen),e.querySelector(`[data-aktion="fliegen"]`).addEventListener(`click`,r.fliegen)}var ef={sternhaufen:`#5fd3ff`,kugelsternhaufen:`#ffd27a`,maser:`#ff6fae`,pulsar:`#b6ff6f`,planetensystem:Ul},tf={Per:`#ff8a65`,Loc:`#ffe066`,LoS:`#ffe066`,SgN:`#4dd0e1`,SgF:`#4dd0e1`,ScN:`#ba68c8`,ScF:`#ba68c8`,Nor:`#81c784`,Out:`#e57373`,OSC:`#e57373`,"3kN":`#fff59d`,"3kF":`#fff59d`},nf=e=>e.typ===`maser`?tf[String(e.extra.Arm)]??ef.maser:ef[e.typ]??`#ffffff`,rf=[{name:K(`vorlage.alles`),filter:{}},{name:K(`vorlage.zwillinge`),filter:{bereiche:{bp_rp:[.75,.88],abs_g:[4.3,5.2]}}},{name:K(`vorlage.riesen`),filter:{bereiche:{bp_rp:[1,null],abs_g:[null,2]}}},{name:K(`vorlage.zwerge`),filter:{schichten:[`nah`],bereiche:{abs_g:[10,null],bp_rp:[null,.8]}}},{name:K(`vorlage.schnell`),filter:{bereiche:{v_tan_kms:[150,null]}}},{name:K(`vorlage.scheibe`),filter:{bereiche:{z:[-300,300]}}},{name:K(`vorlage.kpc`),filter:{bereiche:{distanz_pc:[null,1e3]}}},{name:K(`vorlage.auffaellige`),filter:{flags_maske:13}}];function af(e,t){let n=Object.entries(e.fehlgeschlagen??{});return n.length?`<div class="hinweis">${K(`galaxis.detektorFehler`,{namen:n.map(([e])=>X(t[e]?.titel??e)).join(`, `)})}</div>`:``}function of(e){return e.unzuverlaessig===void 0?``:e.ohne_vertrauenswert!==void 0&&e.sterne>0&&e.ohne_vertrauenswert>=e.sterne?`${K(`galaxis.ohneVertrauenswert`)}<br>`:K(`galaxis.unzuverlaessig`,{n:Y(e.unzuverlaessig)})+(e.ohne_vertrauenswert?K(`galaxis.ungeprueft`,{n:Y(e.ohne_vertrauenswert)}):``)+`<br>`}var sf={kompakt:`art.kompakt`,dunkel:`art.dunkel`,paar:`art.paar`,planet:`art.planet`,brauner_zwerg:`art.braunerZwerg`,stern:`art.stern`,farbe_normal:`art.farbeNormal`,ohne_ks:`art.ohneKs`,selten:`art.selten`,zwergenpaar:`art.zwergenpaar`,rand:`art.rand`};function cf(e){let t=Object.entries(e??{}).filter(([e,t])=>t>0&&e in sf).map(([e,t])=>`${Y(t)} ${K(sf[e])}`);return t.length?`<br>↳ ${K(`galaxis.darunter`)} ${t.join(` · `)}`:``}function lf(e,t){let n=Object.entries(e.fehlalarme??{}).filter(([,e])=>e&&e.erwartet!==null&&e.erwartet!==void 0);return n.length?`<p class="kleingedruckt"><b>${K(`galaxis.zufallErwartet`)}</b><br>`+n.map(([n,r])=>K(`galaxis.zufallZeile`,{titel:X(t[n]?.titel??n),erwartet:Y(r.erwartet??0),treffer:Y(e.treffer[n]??0)})+cf(r.arten)+(typeof r.fremd_erwartet==`number`?`<br>${K(`galaxis.fremdZeile`,{erwartet:Y(r.fremd_erwartet)})}`:typeof r.hintergrund_erwartet==`number`?`<br>${K(`galaxis.hintergrundZeile`,{erwartet:Y(r.hintergrund_erwartet),fehler:Y(Math.max(1,r.hintergrund_fehler??0))})}`:``)).join(`<br>`)+`</p>`:``}function uf(){let e=()=>new Float32Array,t=()=>new Uint8Array;return{anzahl:0,id:new eu(new BigInt64Array),x:e(),y:e(),z:e(),vx:e(),vy:e(),vz:e(),bp_rp:e(),abs_g:e(),dist:e(),ruwe:e(),flags:t(),planeten:t(),rv_bekannt:t(),argus:t(),ir_farbe:e(),fidelity:e()}}function df(e){return`${(e/1e6).toLocaleString(du(),{maximumFractionDigits:1})} MB`}var ff=6e4,pf=class{k;status=null;quelle=`dr4`;filter={};global=null;grenze=null;gesamt=0;neueSterne=0;neueSterneSeit=0;serverWeg=!1;rest=!1;detailBox=null;detailToken=0;objekte=[];objektTypen=new Set([`sternhaufen`,`kugelsternhaufen`,`maser`,`pulsar`,`planetensystem`]);objekteGeladen=!1;planeten=[];zentrum=`sonne`;ausdehnung=1e3;pollTimer=0;geladenFuer=``;constructor(e){this.k=e}get sgraPosition(){let e=this.status?.sgra??{x:8178,y:-8,z:-6.6};return new V(e.x,e.y,e.z)}get r0(){return this.status?.r0_pc??8178}get sonnenlage(){let e=this.status?.sonnenlage;return e?{hoehePc:e.hoehe_pc,pekuliarKms:e.pekuliar_kms}:null}setzeQuelle(e){e!==`demo`&&(e=`dr4`),this.quelle=e,this.geladenFuer=``,Su(`[data-quelle]`).forEach(t=>t.classList.toggle(`aktiv`,t.dataset.quelle===e))}get stand(){return{quelle:this.quelle,zentrum:this.zentrum}}setzeZentrum(e){(e===`sonne`||e===`sgra`)&&(this.zentrum=e,Su(`[data-zentrum]`).forEach(t=>t.classList.toggle(`aktiv`,t.dataset.zentrum===e)),e===`sgra`&&(q(`#s-modell`).checked=!0,this.k.karte.zeigeModell(!0)))}async statusAuffrischen(){await this.aktualisiereStatus()}async init(e){try{this.status=await vu.status()}catch{return}let t=this.status;this.quelle=[`dr4`,`demo`].find(e=>t.kataloge[e]?.sterne)??`dr4`,Su(`[data-quelle]`).forEach(e=>{e.classList.toggle(`aktiv`,e.dataset.quelle===this.quelle),e.addEventListener(`click`,()=>{this.quelle=e.dataset.quelle,Su(`[data-quelle]`).forEach(t=>t.classList.toggle(`aktiv`,t===e)),this.geladenFuer=``,this.aktivieren()})}),q(`#g-schichten`).innerHTML=t.schichten.map(e=>`<label class="schalter"><input type="checkbox" data-schicht="${e.name}" checked /><span></span>${X(e.titel)}</label>`).join(``),q(`#g-bereiche`).innerHTML=Object.entries(t.filter_spalten).map(([e,t])=>`<div class="bereich"><span>${X(t)}</span><input type="number" step="any" placeholder="min" data-min="${e}" /><input type="number" step="any" placeholder="max" data-max="${e}" /></div>`).join(``),q(`#g-flags`).innerHTML=Object.values(e).map(e=>`<label class="schalter"><input type="checkbox" data-flag="${e.bit}" /><span></span>${X(e.titel)}</label>`).join(``),q(`#g-vorlagen`).innerHTML=rf.map((e,t)=>`<button data-vorlage="${t}">${X(e.name)}</button>`).join(``),Su(`[data-vorlage]`).forEach(e=>e.addEventListener(`click`,()=>{this.setzeFormular(rf[Number(e.dataset.vorlage)].filter),this.wendeFilterAn()})),q(`#g-anwenden`).addEventListener(`click`,()=>this.wendeFilterAn()),q(`#g-zuruecksetzen`).addEventListener(`click`,()=>{this.setzeFormular({}),this.wendeFilterAn()}),q(`#g-export`).addEventListener(`click`,()=>this.exportieren()),Su(`[data-zentrum]`).forEach(e=>e.addEventListener(`click`,()=>{Su(`[data-zentrum]`).forEach(t=>t.classList.toggle(`aktiv`,t===e)),this.zentrum=e.dataset.zentrum,this.zentrum===`sgra`&&!q(`#s-modell`).checked&&(q(`#s-modell`).checked=!0,this.k.karte.zeigeModell(!0)),this.startansicht()})),q(`#s-modell`).addEventListener(`change`,e=>this.k.karte.zeigeModell(e.target.checked))}async aktivieren(){await this.aktualisiereStatus(),this.ladeObjekte();let e=`${this.quelle}|${JSON.stringify(this.filter)}`,t=(this.status?.kataloge[this.quelle].sterne??0)>0;t&&(this.geladenFuer!==e||!this.global)?await this.laden(!0):t&&this.global?this.zeigeGlobal(!0):(this.global=uf(),this.rest=!1,this.ausdehnung=8e3,this.k.zeigeAnsicht(this.ansicht(this.global),this.ansichtOptionen(!0)),this.k.plakette(`<span class="punkt" style="background:var(--text-3);box-shadow:none"></span>${K(this.quelle===`demo`?`galaxis.demoLeer`:`galaxis.katalogLeer`)}`,this.quelle===`demo`))}async aktualisiereStatus(){clearTimeout(this.pollTimer);try{this.status=await vu.status()}catch(e){this.serverWeg||this.k.meldung(K(`galaxis.serverWeg`,{fehler:e.message}),!0),this.serverWeg=!0,this.pollTimer=window.setTimeout(()=>this.pollen(),Ed(!1,!0));return}this.serverWeg&&(this.serverWeg=!1,this.k.meldung(K(`galaxis.serverDa`))),this.zeigeKatalog();let e=Object.values(this.status.downloads).some(e=>e.status===`laeuft`||e.status===`wartet`)||this.status.demo_status===`laeuft`;this.pollTimer=window.setTimeout(()=>this.pollen(),Ed(e,!1))}async pollen(){let e=this.status;await this.aktualisiereStatus();let t=this.status;e?.demo_status===`laeuft`&&t.demo_status===`fertig`&&this.quelle===`demo`&&this.k.aktiv()&&(this.k.meldung(K(`galaxis.demoErzeugt`)),await this.laden(!0));for(let n of[`dr4`]){let r=e?.downloads[n],i=t.downloads[n],a=r?.status===`laeuft`&&i.status!==`laeuft`,o=e?.kataloge[n]?.auswertung?.ausgewertet_am!==t.kataloge[n]?.auswertung?.ausgewertet_am&&!!t.kataloge[n]?.auswertung;a&&this.k.meldung(`${n.toUpperCase()}: ${i.meldung}`,i.status===`fehler`||i.status===`pausiert`);let s=(t.kataloge[n]?.sterne??0)-(e?.kataloge[n]?.sterne??0);if(this.quelle!==n)continue;s>0&&(this.neueSterne+=s,this.neueSterneSeit||=Date.now());let c=this.neueSterneSeit>0&&Date.now()-this.neueSterneSeit>ff;if((a||o||c)&&this.k.aktiv()&&t.kataloge[n].sterne){let e=this.neueSterne;this.neueSterne=0,this.neueSterneSeit=0,await this.laden(!1),e>0&&!a&&this.k.meldung(K(`galaxis.neueSterne`,{n:Y(e)}))}}}zeigeKatalog(){let e=this.status;if(!e)return;let t=e.kataloge[this.quelle];if(!t)return;let n=this.quelle!==`demo`,r=e.downloads.dr4,i=e.schichten.map(e=>{let i=t.schichten[e.name]??{kacheln:0,bytes:0},a=!i.sterne,o=n?i.kacheln/r.kacheln_pro_schicht:+!!i.kacheln,s=e.titel.replace(/\s*\([^)]*\)/g,``),c=`${e.titel} · ${K(`galaxis.schichtZeile`,{n:Y(i.sterne??0),mb:df(i.bytes),quelle:e.entfernung===`parallaxe`?K(`panel.parallaxe`):`Bailer-Jones`})}`;return`<div class="schicht-zeile ${a?`leer`:``}" title="${X(c)}"><div class="kopf-z"><b>${X(s)}</b>
          <span class="mono">${a?``:`${Y(i.sterne??0)} · `}${n?K(`galaxis.kachelnKurz`,{n:i.kacheln,gesamt:r.kacheln_pro_schicht}):``}</span></div>
        ${a?``:`<div class="balken-hg"><div style="width:${Math.round(o*100)}%"></div></div>`}</div>`}).join(``),a=t.auswertung,o=``;t.sterne&&a?o=`<div class="auswertung-kurz"><span>${K(`galaxis.markierungenKurz`,{n:Y(Object.values(a.treffer).reduce((e,t)=>e+t,0))})}</span>`+(a.vollstaendig===!1?`<span class="marke-zwischen" title="${X(K(`galaxis.zwischenstandInfo`))}">${K(`galaxis.zwischenstand`)}</span>`:``)+`</div>`+af(a,e.detektoren)+`<details class="erweitert"><summary>${K(`galaxis.details`)}</summary><p class="kleingedruckt">${K(`galaxis.ausgewertet`,{n:Y(a.sterne)})}<br>`+of(a)+(a.vollstaendig===!1?`${K(`galaxis.zwischenstandInfo`)}<br>`:``)+`${X(a.ausgewertet_am.replace(`T`,` `).replace(`+00:00`,` UTC`))}</p>`+lf(a,e.detektoren)+`</details>`:t.sterne&&(o=`<div class="kleingedruckt">${K(`galaxis.nichtAusgewertet`)}</div>`),q(`#g-katalog`).innerHTML=i+o;let s=``,c=``;if(n){let n=r.status===`laeuft`||r.status===`wartet`,i=e.schichten.every(e=>(t.schichten[e.name]?.kacheln??0)>=r.kacheln_pro_schicht);s=n&&r.stopp_angefordert?`<button class="knopf" disabled>${K(`galaxis.wirdAngehalten`)}</button>`:n?`<button id="g-stopp" class="knopf geist">${K(`galaxis.anhalten`)}</button>`:`<button id="g-start" class="knopf haupt" ${i?`disabled`:``}>${K(t.sterne?`galaxis.fortsetzen`:`galaxis.laden`,{quelle:this.quelle.toUpperCase()})}</button>`,t.sterne&&(s+=`<button id="g-neu" class="knopf geist" title="${K(`galaxis.ansichtTitel`)}">${K(`galaxis.ansicht`)}</button><button id="g-auswerten" class="knopf geist" title="${K(`galaxis.auswertenTitel`)}">${K(`galaxis.auswerten`)}</button>`);let a=r.restzeit_s?` · ${K(`galaxis.restzeit`,{dauer:Du(r.restzeit_s)})}`:``;c=(r.meldung?X(r.meldung).replace(/\n/g,`<br>`):``)+a,r.status===`pausiert`&&(c=`<span style="color:var(--gelb)">${K(`galaxis.pausiert`)}</span> ${c}`);let o=e.archiv;o.fehler?c+=`<br><span style="color:var(--rot)">✕ ${X(o.fehler)}</span>`:o.angemeldet||o.datei_vorhanden||i||(c+=`${c?`<br>`:``}${K(`galaxis.anonym`)}`)}else s=e.demo_status===`laeuft`?`<button class="knopf haupt" disabled>${K(`galaxis.erzeugeDemo`)}</button>`:`<button id="g-demo" class="knopf ${t.sterne?`geist`:`haupt`}">${K(t.sterne?`galaxis.demoNeu`:`galaxis.demoErzeugen`)}</button>`,t.sterne&&e.demo_status!==`laeuft`&&(s+=`<button id="g-neu" class="knopf geist" title="${K(`galaxis.ansichtTitel`)}">${K(`galaxis.ansicht`)}</button><button id="g-auswerten" class="knopf geist" title="${K(`galaxis.auswertenTitel`)}">${K(`galaxis.auswerten`)}</button>`),c=K(`galaxis.demoText`);q(`#g-aktionen`).innerHTML=s,q(`#g-meldung`).innerHTML=c,q(`#g-start`)?.addEventListener(`click`,async()=>{await vu.download(`start`,`dr4`),this.aktualisiereStatus()}),q(`#g-stopp`)?.addEventListener(`click`,async e=>{let t=e.currentTarget;t.disabled=!0,t.textContent=K(`galaxis.wirdAngehalten`),await vu.download(`stopp`,`dr4`),this.aktualisiereStatus()}),q(`#g-neu`)?.addEventListener(`click`,()=>this.laden(!1)),q(`#g-auswerten`)?.addEventListener(`click`,async e=>{let t=e.currentTarget;t.disabled=!0,t.textContent=K(`galaxis.werteAus`);try{await vu.auswerten(this.quelle),this.k.meldung(K(`galaxis.ausgewertetMeldung`)),await this.aktualisiereStatus(),await this.laden(!1)}catch(e){this.k.meldung(K(`galaxis.auswertungFehler`,{fehler:e.message}),!0),await this.aktualisiereStatus()}}),q(`#g-demo`)?.addEventListener(`click`,async()=>{await vu.demo(),this.aktualisiereStatus()})}async ladeObjekte(){if(this.objekteGeladen)this.zeigeObjekte();else try{let e=await vu.objekte();this.objekte=e.objekte,this.objekteGeladen=Object.keys(e.fehler).length===0,this.objekteGeladen||this.k.meldung(K(`galaxis.katalogeFehlen`,{liste:Object.keys(e.fehler).join(`, `)}),!0),this.zeigeObjekte(e.fehler)}catch(e){q(`#objekt-ebenen`).innerHTML=`<p class="kleingedruckt">${K(`galaxis.objekteFehler`,{fehler:X(e.message)})}</p>`}}zeigeObjekte(e={}){if(!this.k.aktiv())return;this.k.karte.ladeObjekte(this.objekte,nf),this.k.karte.setzeObjektSichtbar(this.objektTypen);let t=this.status?.objekttypen??{},n=e=>this.objekte.filter(t=>t.typ===e).length;q(`#objekt-ebenen`).innerHTML=Object.entries(t).map(([t,r])=>`
      <div class="ebene ${this.objektTypen.has(t)?``:`aus`}" data-objekttyp="${t}">
        <span class="farbpunkt" style="color:${ef[t]??`#fff`}"></span><span>${X(Zd[t]??r)}</span>
        <span class="anzahl">${Y(n(t))}</span>${rd()}
        <label class="schalter"><input type="checkbox" ${this.objektTypen.has(t)?`checked`:``}/><span></span></label>
        <div class="ebene-info">${X(r)}${e[t]?` · <span style="color:var(--rot)">${K(`galaxis.nichtErreichbar`)}</span>`:``}${t===`maser`?` · ${K(`galaxis.farbeArm`)}`:``}</div>
      </div>`).join(``),Su(`[data-objekttyp]`).forEach(e=>e.addEventListener(`click`,t=>{t.preventDefault();let n=e.dataset.objekttyp;this.objektTypen.has(n)?this.objektTypen.delete(n):this.objektTypen.add(n),e.classList.toggle(`aus`,!this.objektTypen.has(n)),e.querySelector(`input`).checked=this.objektTypen.has(n),this.k.karte.setzeObjektSichtbar(this.objektTypen)}))}ansicht(e){let t=this.quelle;return{art:`galaxis`,feld:e,planeten:this.planeten,radius:this.ausdehnung,demo:t===`demo`,release:`dr4`,kandidatQuelle:{quelle:`galaxis`,katalog:t},stern:e=>vu.stern(t,e),live:e=>vu.live(t,e),mitbeweger:{standard:this.status?.mitbeweger??{radius_pc:10,max_dv_kms:3},suche:(e,n,r)=>vu.mitbeweger(t,e,n,r)},bahn:e=>vu.bahn(t,e),lichtkurve:e=>vu.lichtkurve(t,e),gruppen:{standard:this.status?.haufen??{radius_pc:40,max_radius_pc:150},suche:(e,n)=>vu.haufen(t,e,n)}}}ansichtOptionen(e){return this.zentrum===`sgra`?{kamera:e,zentrum:this.sgraPosition,rasterRadius:15e3,mitRichtungen:!1}:{kamera:e,zentrum:new V,rasterRadius:this.rasterRadius(),mitRichtungen:!0}}rasterRadius(){return Math.min(this.ausdehnung,15e3)}async laden(e){let t=this.quelle;this.k.plakette(`<span class="punkt" style="background:var(--signal)"></span>${K(`galaxis.ladeSterne`)}`,t===`demo`);try{let[n,r]=await Promise.all([t===`demo`?[]:vu.planeten(t).catch(()=>[]),vu.sterne(t,this.filter)]);this.planeten=n,this.global=r.feld,this.grenze=r.grenze,this.gesamt=r.gesamt,this.rest=r.rest,this.detailBox=null,this.geladenFuer=`${t}|${JSON.stringify(this.filter)}`;let i=Float32Array.from(r.feld.dist).filter(Number.isFinite).sort();if(this.ausdehnung=i.length?Math.max(100,i[Math.floor(i.length*.98)]):1e3,!this.k.aktiv())return;this.zeigeGlobal(e)}catch(e){this.k.meldung(K(`galaxis.sterneFehler`,{fehler:e.message}),!0)}}zeigeGlobal(e){this.global&&(this.k.zeigeAnsicht(this.ansicht(this.global),this.ansichtOptionen(e)),this.zeigeErgebnis(0))}zeigeErgebnis(e){let t=this.global?.anzahl??0,n=this.rest;q(`#g-ergebnis`).innerHTML=`${K(`galaxis.passen`,{n:Y(this.gesamt)})} `+K(n?`galaxis.stichprobe`:`galaxis.alleGezeigt`,{n:Y(t)})+(e?` ${K(`galaxis.nachgeladen`,{n:Y(e)})}`:n?` ${K(`galaxis.mehrBeimZoomen`)}`:`.`);let r=this.quelle.toUpperCase(),i=t+e>=this.gesamt?K(`galaxis.plaketteSterne`,{n:Y(this.gesamt)}):K(`galaxis.plaketteStichprobe`,{n:Y(t+e),gesamt:Y(this.gesamt)});this.k.plakette(`<span class="punkt"${this.quelle===`demo`?` style="background:var(--signal)"`:``}></span>${r} · ${i} · ${K(`galaxis.plaketteObjekte`,{n:Y(this.objekte.length)})}`,this.quelle===`demo`)}async kameraRuhe(){if(!this.global||!this.rest)return;let e=this.k.karte,t=e.kameraAbstand;if(t>this.ausdehnung*.4)return;let n=e.ziel,r=Math.min(Math.max(t*1.4,15),this.ausdehnung),i=this.detailBox;if(i&&i.mitte.distanceTo(n)<i.halb*.3&&Math.abs(r/i.halb-1)<.4)return;let a=++this.detailToken;try{let e=await vu.sterne(this.quelle,{...this.filter,box:{x:n.x,y:n.y,z:n.z,halb:r},ab_zufall:this.grenze});if(a!==this.detailToken||!this.k.aktiv()||!this.global)return;this.detailBox={mitte:n,halb:r};let t=_u(this.global,e.feld);this.k.zeigeAnsicht(this.ansicht(t),{kamera:!1}),this.zeigeErgebnis(t.anzahl-this.global.anzahl)}catch(e){this.k.meldung(K(`galaxis.nachladenFehler`,{fehler:e.message}),!0)}}startansicht(){let e=this.ansichtOptionen(!0);this.k.karte.setzeZentrum(e.zentrum,e.rasterRadius,e.mitRichtungen)}leseFormular(){let e={};Su(`[data-min]`).forEach(t=>{let n=t.dataset.min,r=q(`[data-max="${n}"]`).value,i=e=>e.trim()===``||!Number.isFinite(Number(e))?null:Number(e),a=[i(t.value),i(r)];(a[0]!==null||a[1]!==null)&&(e[n]=a)});let t=Su(`[data-schicht]`),n=t.filter(e=>e.checked).map(e=>e.dataset.schicht),r=Su(`[data-flag]`).filter(e=>e.checked).reduce((e,t)=>e|Number(t.dataset.flag),0);return{schichten:n.length===t.length?null:n,bereiche:e,flags_maske:r,entfernung_quelle:q(`#g-entfernung`).value,nur_mit_rv:q(`#g-rv`).checked}}setzeFormular(e){Su(`[data-min], [data-max]`).forEach(e=>e.value=``);for(let[t,[n,r]]of Object.entries(e.bereiche??{}))q(`[data-min="${t}"]`).value=n===null?``:String(n),q(`[data-max="${t}"]`).value=r===null?``:String(r);Su(`[data-schicht]`).forEach(t=>t.checked=!e.schichten||e.schichten.includes(t.dataset.schicht)),Su(`[data-flag]`).forEach(t=>t.checked=!!((e.flags_maske??0)&Number(t.dataset.flag))),q(`#g-entfernung`).value=e.entfernung_quelle??`alle`,q(`#g-rv`).checked=!!e.nur_mit_rv}async wendeFilterAn(){this.filter=this.leseFormular(),this.status?.kataloge[this.quelle].sterne?(await this.laden(!1),this.k.meldung(K(`galaxis.filterAngewendet`,{n:Y(this.gesamt)}))):this.k.meldung(K(`galaxis.katalogLeerMeldung`))}async suche(e){let t=await vu.suche(this.quelle,e);if(t.art===`stern`&&t.source_id){let e=this.k.indexVon(t.source_id);if(e===void 0&&this.global){let n=(await vu.stern(this.quelle,t.source_id)).werte,r=await vu.sterne(this.quelle,{box:{x:n.x,y:n.y,z:n.z,halb:5}});this.k.zeigeAnsicht(this.ansicht(_u(this.global,r.feld)),{kamera:!1}),e=this.k.indexVon(t.source_id)}e!==void 0&&(await this.k.waehleStern(e,!0),t.name&&this.k.meldung(K(`galaxis.gefunden`,{name:t.name})))}else if(t.art===`objekt`&&t.objekt)this.objektTypen.has(t.objekt.typ)||(this.objektTypen.add(t.objekt.typ),this.zeigeObjekte()),this.k.waehleObjekt(t.objekt,!0);else if(t.art===`ort`&&t.ort){let n=new V(t.ort.x,t.ort.y,t.ort.z);this.k.karte.zeigeOrt(n,t.name??e),this.k.karte.fliegeZuPunkt(n,Math.max(n.length()*.08,10)),this.k.meldung(t.meldung??K(`galaxis.positionVon`,{name:t.name??e}))}else this.k.meldung(t.meldung??K(`galaxis.nichtsGefunden`),!0)}async exportieren(){try{this.k.meldung(K(`galaxis.exportLaeuft`));let{datei:e,geliefert:t,passend:n}=await vu.exportiere(this.quelle,this.filter),r=document.createElement(`a`);r.href=URL.createObjectURL(e),r.download=`gaia_galaxis_${this.quelle}.zip`,r.click(),setTimeout(()=>URL.revokeObjectURL(r.href),5e3),n>t?this.k.meldung(K(`galaxis.exportAbgeschnitten`,{n:Y(t),gesamt:Y(n)}),!0):this.k.meldung(K(`galaxis.exportFertig`,{n:Y(t)}))}catch(e){this.k.meldung(K(`galaxis.exportFehler`,{fehler:e.message}),!0)}}};function mf(e,t,n){let r=!1;for(let i=0,a=n.length-1;i<n.length;a=i++){let[o,s]=n[i],[c,l]=n[a];s>t!=l>t&&e<(c-o)*(t-s)/(l-s)+o&&(r=!r)}return r}var hf=e=>{if(!e.length)return NaN;let t=[...e].sort((e,t)=>e-t),n=t.length>>1;return t.length%2?t[n]:(t[n-1]+t[n])/2};function gf(e,t,n){let r=[],i=[],a=Xl.map(()=>0),o=0,s=0,c=0,l=1/0,u=-1/0;for(let d of t){o++;let t=e.dist[d];Number.isFinite(t)&&(r.push(t),l=Math.min(l,t),u=Math.max(u,t)),Number.isFinite(e.vx[d])&&i.push(Math.hypot(e.vx[d],e.vy[d]||0,e.vz[d]||0)),e.rv_bekannt[d]&&s++,e.flags[d]&n&&c++,Xl.forEach(([,t],n)=>{e.flags[d]&t&&a[n]++})}return{anzahl:o,distMedian:hf(r),distMin:r.length?l:NaN,distMax:r.length?u:NaN,tempoMedian:hf(i),mitRadialgeschwindigkeit:s,unzuverlaessig:c,detektoren:a}}function _f(e,t){let n=(e,t=4)=>Number.isFinite(e)?e.toFixed(t):``,r=[`source_id,x_pc,y_pc,z_pc,distanz_pc,vx_kms,vy_kms,vz_kms,bp_rp,abs_g,ruwe,w1_w3,vertrauen,detektor_bits`];for(let i of t)r.push([e.id.at(i),n(e.x[i]),n(e.y[i]),n(e.z[i]),n(e.dist[i]),n(e.vx[i],2),n(e.vy[i],2),n(e.vz[i],2),n(e.bp_rp[i],3),n(e.abs_g[i],3),n(e.ruwe[i],3),n(e.ir_farbe[i],3),n(e.fidelity[i],3),String(e.flags[i])].join(`,`));return r.join(`
`)+`
`}function vf(e,t){return e.id.stellen(t)}var yf=class{knopf;onFertig;flaeche;weg=[];zeichnet=!1;an=!1;constructor(e,t,n){this.knopf=t,this.onFertig=n,this.flaeche=document.createElement(`canvas`),this.flaeche.id=`lasso-flaeche`,this.flaeche.className=`versteckt`,e.appendChild(this.flaeche),t.addEventListener(`click`,()=>this.schalte(!this.an)),this.flaeche.addEventListener(`pointerdown`,e=>{this.zeichnet=!0,this.weg=[this.ort(e)],this.flaeche.setPointerCapture(e.pointerId)}),this.flaeche.addEventListener(`pointermove`,e=>{this.zeichnet&&(this.weg.push(this.ort(e)),this.male())}),this.flaeche.addEventListener(`pointerup`,()=>{if(!this.zeichnet)return;this.zeichnet=!1;let e=this.weg;this.schalte(!1),e.length>2&&this.onFertig(e)})}get aktiv(){return this.an}schalte(e){this.an=e,this.zeichnet=!1,this.weg=[],this.knopf.classList.toggle(`aktiv`,e),this.flaeche.classList.toggle(`versteckt`,!e),e&&(this.flaeche.width=this.flaeche.clientWidth,this.flaeche.height=this.flaeche.clientHeight),this.male()}ort(e){let t=this.flaeche.getBoundingClientRect();return[e.clientX-t.left,e.clientY-t.top]}male(){let e=this.flaeche.getContext(`2d`);if(e&&(e.clearRect(0,0,this.flaeche.width,this.flaeche.height),!(this.weg.length<2))){e.beginPath(),e.moveTo(...this.weg[0]);for(let t of this.weg)e.lineTo(...t);e.closePath(),e.fillStyle=`rgba(242,169,59,0.10)`,e.strokeStyle=`rgba(242,169,59,0.95)`,e.setLineDash([5,4]),e.fill(),e.stroke()}}};function bf(e,t,n,r,i){e.innerHTML=`<h3>${K(`mb.titel`)}</h3>
    <p class="kleingedruckt">${K(`mb.einleitung`)}</p>
    <div class="paar">
      <label>${K(`mb.umkreis`)}<input data-mb="radius" type="number" min="1" max="50" step="1" value="${r.standard.radius_pc}" /></label>
      <label>${K(`mb.dv`)}<input data-mb="dv" type="number" min="0.5" max="15" step="0.5" value="${r.standard.max_dv_kms}" /></label>
    </div>
    <button class="knopf breit haupt" data-mb="los">${K(`mb.finden`)}</button>
    <div data-mb="ergebnis"></div>`;let a=t=>e.querySelector(`[data-mb="${t}"]`),o=e.querySelector(`[data-mb="ergebnis"]`);e.querySelector(`[data-mb="los"]`).addEventListener(`click`,async()=>{o.innerHTML=`<div class="lade-text">${K(`mb.sucht`)}</div>`;try{let e=await r.suche(Number(a(`radius`).value),Number(a(`dv`).value));xf(o,t,n,e,i)}catch(e){o.innerHTML=`<div class="hinweis">${X(e.message)}</div>`}})}function xf(e,t,n,r,i){let a=vf(t,r.treffer.map(e=>e.source_id)),o=e=>({index:a.get(e.source_id)??null,pos:[e.x,e.y,e.z]}),s=r.treffer.filter(e=>e.sicher).length,c=r.anzahl>3&&r.anzahl>3*r.zufall_erwartet;e.innerHTML=`
    <div class="treffer-karte" style="color:${c?`var(--ok)`:`var(--text-2)`}">
      <div class="t">${K(`mb.anzahl`,{n:Y(r.anzahl)})}<span class="mono">${K(`mb.zufall`,{n:J(r.zufall_erwartet,1)})}</span></div>
      <p>${K(`mb.sicher`,{sicher:Y(s),kandidaten:Y(r.treffer.length-s),geprueft:Y(r.geprueft)})}</p>
      ${r.gebunden?`<p>${K(`mb.gebunden`,{n:Y(r.gebunden),m:J(r.masse_sonnen,2)})}</p>`:``}
      ${r.monte_carlo?`<p>${K(`mb.monteCarlo`,{n:Y(r.wahrscheinlich??0),alle:Y(r.treffer.length),z:Y(r.monte_carlo)})}</p>`:``}
      <p>${K(r.anzahl===0?`mb.niemand`:c?`mb.deutlich`:`mb.kaum`)}</p>
      ${r.hinweis?`<p><b>${X(r.hinweis)}</b></p>`:``}
    </div>
    <div class="liste">${r.treffer.slice(0,60).map((e,t)=>`
      <div class="zeile" data-n="${t}"><span class="id">${X(e.source_id)}</span><span class="wert">${J(e.dv_kms,1)} km/s</span>
      <span class="neben">${K(`mb.entfernt`,{n:J(e.abstand_pc,2)})} · ${K(e.sicher?`mb.bestaetigt`:`mb.kandidat`)}${e.wahrscheinlichkeit===void 0?``:` · ${K(`mb.prozent`,{p:Y(100*e.wahrscheinlichkeit)})}`}${e.gebunden?` · <b style="color:var(--ok)">${K(`mb.gebundenKurz`)}</b> (${J(e.dv_quer_kms,2)} < ${J(e.v_flucht_kms,2)} km/s${e.p_gebunden===void 0?``:`, ${K(`mb.prozent`,{p:Y(100*e.p_gebunden)})}`})`:``}</span></div>`).join(``)}</div>
    ${r.anzahl>60?`<p class="kleingedruckt">${K(`mb.gezeigt`,{n:Y(60),alle:Y(r.treffer.length)})}</p>`:``}`,e.querySelectorAll(`[data-n]`).forEach(e=>e.addEventListener(`click`,()=>{let t=r.treffer[Number(e.dataset.n)],n=a.get(t.source_id);n===void 0?i.zeigeOrt([t.x,t.y,t.z],t.source_id):i.waehleStern(n)})),r.treffer.length&&(i.hebeHervor(new Set([n,...a.values()])),i.verbinde({index:n,pos:[t.x[n],t.y[n],t.z[n]]},r.treffer.map(o)))}function Sf(e,t,n,r){let i=gf(t,n,r.unzuverlaessigBit),a=(e,t,n=``)=>`<div class="wert-kachel"><div class="k">${e}</div><div class="v">${t}${n?` <small>${n}</small>`:``}</div></div>`,o=n.filter(e=>t.flags[e]&13).map(e=>t.id.at(e));e.innerHTML=`
    <div class="kopfbereich"><button class="mini" data-aw="zu" title="${K(`hr.aufhebenTitel`)}">✕</button>
      <div class="objekt-art">${K(`lasso.titel`)}</div><div class="objekt-name">${K(`lasso.sterne`,{n:Y(i.anzahl)})}</div></div>
    <div class="detail-inhalt">
      <p class="hinweis">${K(`lasso.kegel`)}</p>
      <div class="abschnitt"><div class="werte">
        ${a(K(`lasso.distMedian`),J(i.distMedian,1),`pc`)}
        ${a(K(`lasso.spanne`),`${J(i.distMin,0)}–${J(i.distMax,0)}`,`pc`)}
        ${a(K(`lasso.tempoMedian`),J(i.tempoMedian,1),`km/s`)}
        ${a(K(`lasso.mitRv`),Y(i.mitRadialgeschwindigkeit))}
        ${a(K(`panel.unzuverlaessig`),Y(i.unzuverlaessig))}
      </div></div>
      <div class="abschnitt"><h3>${K(`lasso.auffaellig`)}</h3>${i.detektoren.map((e,t)=>{let n=r.titelVon(t);return`<div class="planet-zeile" style="color:${Hl[n.id]}"><span class="kugel"></span><span style="color:var(--text)">${X(n.titel)}</span><span class="neben">${Y(e)}</span></div>`}).join(``)}</div>
      <button class="knopf breit haupt" data-aw="csv">${K(`lasso.csv`)}</button>
      <button class="knopf breit" data-aw="pruefen" ${o.length?``:`disabled`}>${K(`lasso.pruefliste`,{n:Y(Math.min(500,o.length))})}</button>
      <button class="knopf breit geist" data-aw="zu2">${K(`hr.aufhebenTitel`)}</button>
    </div>`;let s=t=>e.querySelector(`[data-aw="${t}"]`);s(`zu`).addEventListener(`click`,r.aufheben),s(`zu2`).addEventListener(`click`,r.aufheben),s(`pruefen`).addEventListener(`click`,()=>r.zurPruefliste(o.slice(0,500))),s(`csv`).addEventListener(`click`,()=>{let e=URL.createObjectURL(new Blob([_f(t,n)],{type:`text/csv;charset=utf-8`})),r=document.createElement(`a`);r.href=e,r.download=`gaia_auswahl_${n.length}_sterne.csv`,r.click(),setTimeout(()=>URL.revokeObjectURL(e),1e4)})}var Cf={duenne_scheibe:`bahn.duenneScheibe`,dicke_scheibe:`bahn.dickeScheibe`,halo:`bahn.halo`,hercules_strom:`bahn.hercules`},wf=e=>new Promise(t=>setTimeout(t,e));function Tf(e,t,n){e.innerHTML=`<h3>${K(`bahn.titel`)}</h3>
    <p class="kleingedruckt">${K(`bahn.einleitung`)}</p>
    <button class="knopf breit haupt" data-bahn="los">${K(`bahn.berechnen`)}</button>
    <div data-bahn="ergebnis"></div>`;let r=e.querySelector(`[data-bahn="ergebnis"]`),i=e.querySelector(`[data-bahn="los"]`);i.addEventListener(`click`,async()=>{i.disabled=!0;let e=Date.now();try{let a=await t();for(;a.status===`rechnet`&&n.aktiv();){let n=Math.round((Date.now()-e)/1e3);r.innerHTML=`<div class="lade-text">${K(`bahn.rechnet`,{s:n})}${a.c_teil===!1?` ${K(`bahn.ohneC`)}`:``}</div>`,await wf(1500),a=await t()}if(!n.aktiv())return;if(a.status===`fehler`)throw Error(a.meldung??K(`bahn.fehler`));for(r.innerHTML=Df(a),i.textContent=K(`bahn.neuZeigen`),n.zeige(a.punkte??null);a.faecher_status===`rechnet`&&n.aktiv();)await wf(3e3),a=await t();if(!n.aktiv())return;r.innerHTML=Df(a),a.faecher?.length&&n.zeigeFaecher(a.faecher)}catch(e){r.innerHTML=`<div class="hinweis">${X(e.message)}</div>`}finally{i.disabled=!1}})}function Ef(e,t,n,r=1){let i=J(e===void 0?void 0:e*r,n);return t?`${i} <small>(${J(t[0]*r,n)}–${J(t[2]*r,n)})</small>`:i}function Df(e){let t=(e,t,n=``)=>`<div class="wert-kachel"><div class="k">${e}</div><div class="v">${t}${n?` <small>${n}</small>`:``}</div></div>`,n=e.streuung??{},r=e.population?Object.entries(e.population.wahrscheinlichkeit).sort((e,t)=>t[1]-e[1]).map(([e,t])=>`<div class="schicht-zeile"><div class="kopf-z"><b>${X(Cf[e]?K(Cf[e]):e)}</b><span class="mono">${J(100*t,1)} %</span></div>
        <div class="balken-hg"><div style="width:${Math.round(100*t)}%"></div></div></div>`).join(``):`<p class="kleingedruckt">${K(`bahn.ohneRvEinordnung`)}</p>`,i=e.faecher_status===`rechnet`?`<p class="lade-text">${K(`bahn.faecherRechnet`)}</p>`:e.monte_carlo?`<p class="kleingedruckt">${K(`bahn.faecher`,{n:e.monte_carlo})}</p>`:e.faecher_status===`fehler`?``:`<p class="kleingedruckt">${K(`bahn.ohneFehler`)}</p>`;return`
    <div class="werte">
      ${t(K(`bahn.peri`),Ef(e.rperi_kpc,n.rperi_kpc,2),`kpc`)}
      ${t(K(`bahn.apo`),Ef(e.rapo_kpc,n.rapo_kpc,2),`kpc`)}
      ${t(K(`bahn.zmax`),Ef(e.zmax_kpc,n.zmax_kpc,0,1e3),`pc`)}
      ${t(K(`doppel.exzentrizitaet`),Ef(e.exzentrizitaet,n.exzentrizitaet,3),K(`doppel.kreis`))}
      ${t(K(`doppel.umlauf`),J(e.umlauf_myr,0),K(`objekt.mioJahre`))}
    </div>
    ${i}
    <h3 style="margin-top:12px">${K(`bahn.zugehoerigkeit`)}</h3>${r}
    ${e.ohne_radialgeschwindigkeit?`<p class="hinweis">${K(`bahn.ohneRv`)}</p>`:``}
    <p class="kleingedruckt">${K(`bahn.legende`,{modell:X(e.potential),r0:J(e.ro_kpc,2),v0:J(e.vo_kms,1),s:J(e.rechenzeit_s,1)})}</p>`}var Of=300,kf=110,Af=6;function jf(e){let t=e.punkte??[];if(t.length<2)return``;let n=t.map(e=>e[0]),r=t.map(e=>e[1]),i=Math.min(...n),a=Math.max(...n),o=Math.min(...r,-.005),s=Math.max(...r,.005),c=e=>Af+(e-i)/(a-i||1)*288,l=e=>Af+(s-e)/(s-o)*98,u=(e.dips??[]).filter(e=>e.urteil===`bestaetigt`),d=e=>e[2]>3&&u.some(t=>Math.abs(t.jahr-e[0])<1.5/365.25),f=K(`licht.achse`,{a:`${J(100*o,1)} %`,b:`+${J(100*s,1)} %`});return`<svg class="lichtkurve" viewBox="0 0 ${Of} ${kf}" role="img" aria-label="${X(f)}">
    <line x1="${Af}" x2="294" y1="${l(0).toFixed(1)}" y2="${l(0).toFixed(1)}"/>
    ${t.map(e=>`<circle cx="${c(e[0]).toFixed(1)}" cy="${l(e[1]).toFixed(1)}" r="${d(e)?3:1.8}"${d(e)?` class="dip"`:``}/>`).join(``)}
  </svg>
  <div class="lichtkurve-achse"><span>${Math.floor(i)}</span><span>${X(f)}</span><span>${Math.floor(a)}</span></div>`}function Mf(e){if(e.status===`kein_partner`)return`<p class="hinweis">${K(`licht.kein_partner`)}</p>`;let t=Y(e.messungen??0);if(e.status===`zu_wenig`)return`<p class="hinweis">${K(`licht.zu_wenig`,{n:t})}</p>`;let n=(e.dips??[]).filter(e=>e.urteil===`bestaetigt`).sort((e,t)=>t.tiefe-e.tiefe),r=n.length?J(100*n[0].tiefe,1):``;return`<p><b>${e.status===`ruhig`?K(`licht.ruhig`,{n:t}):e.status===`schwankt`?K(`licht.schwankt`,{s:J(100*(e.streuung??0),1)}):e.status===`einzelne`?K(`licht.einzelne`,{n:Y(e.dips?.length??0),w:Y(e.widerlegt??0)}):n.length===1?K(`licht.dipEiner`,{t:r}):K(`licht.dips`,{n:Y(n.length),t:r})}.</b>${n.length||e.status===`schwankt`?` ${K(`licht.natuerlich`)}`:``}</p>
    ${jf(e)}
    ${n.slice(0,5).map(e=>`<div class="kleingedruckt mono">${K(`licht.dipZeile`,{j:e.jahr.toFixed(2),t:J(100*e.tiefe,1),s:J(e.sigma,1)})}</div>`).join(``)}
    ${n.length||e.aufhellungen_bestaetigt?`<p class="kleingedruckt">${K(`licht.gegenprobe`,{n:Y(e.aufhellungen_bestaetigt??0)})}</p>`:``}
    <p class="kleingedruckt">${K(`licht.grenze`,{n:t,t:Y(e.naechte??0),s:J(100*(e.streuung??0),2)})}</p>`}function Nf(e,t,n){e.innerHTML=`<h3>${K(`licht.titel`)}</h3>
    <p class="kleingedruckt">${K(`licht.einleitung`)}</p>
    <button class="knopf breit haupt" data-licht="los">${K(`licht.laden`)}</button>
    <div data-licht="ergebnis"></div>`;let r=e.querySelector(`[data-licht="ergebnis"]`),i=e.querySelector(`[data-licht="los"]`);i.addEventListener(`click`,async()=>{i.disabled=!0,r.innerHTML=`<div class="lade-text">${K(`licht.laedt`)}</div>`;try{let e=await t();if(!n())return;r.innerHTML=Mf(e),i.textContent=K(`licht.neu`)}catch(e){r.innerHTML=`<div class="hinweis">${X(e.message)}</div>`}finally{i.disabled=!1}})}function Pf(e){let t=e=>Number.isInteger(Math.round(e*100)/100)?0:e>=10?1:2;return e>=1e3?`${J(e/1e3,t(e/1e3))} kpc`:e>=1?`${J(e,e>=100?0:t(e))} pc`:`${Y(e*206265)} ${K(`einheit.ae`)}`}function Ff(e){let t=e.length()||1;return[(Math.atan2(e.y,e.x)*180/Math.PI+360)%360,Math.asin(e.z/t)*180/Math.PI]}function If(e,t){let n={ziel:q(`#hud-ziel`),abstand:q(`#hud-abstand`),l:q(`#hud-l`),b:q(`#hud-b`),balken:q(`#hud-massstab-balken`),text:q(`#hud-massstab-text`)},r=0;function i(){if(requestAnimationFrame(i),++r%6||document.body.classList.contains(`ohne-daten`))return;let a=e.ziel,o=e.kameraAbstand,s=a.length(),c=t();if(s<.001)n.ziel.textContent=K(`hud.sonne`);else if(a.distanceTo(c)<1)n.ziel.textContent=`SGR A*`;else{let[e,t]=Ff(a);n.ziel.textContent=`l ${J(e,2)}° b ${J(t,2)}° · ${Pf(s)}`}n.abstand.textContent=Pf(o);let[l,u]=Ff(a.clone().sub(e.kamera.position));n.l.textContent=`${J(l,1)}°`,n.b.textContent=`${J(u,1)}°`;let d=q(`#buehne`).clientHeight||1,f=2*o*Math.tan(e.kamera.fov/2*Math.PI/180)/d,p=f*110,m=10**Math.floor(Math.log10(p)),h=[5,2,1].map(e=>e*m).find(e=>e<=p)??m;n.balken.style.width=`${Math.round(h/f)}px`,n.text.textContent=Pf(h)}requestAnimationFrame(i),setInterval(()=>{q(`#st-utc`).textContent=new Date().toISOString().slice(11,19);let t=e.zeitJahre;q(`#st-epoche`).textContent=t===0?`J2017.5`:Math.abs(t)<1e5?`J${Math.round(2017.5+t)}`:`J2017.5 ${Ou(t,!0)}`},250)}var Lf={quelle:`scanner/bahnunsicherheit.py (galpy, McMillan17)`,sterne:400,ziehungen:10,zeit_myr:[1,3,10,30,100,300,600,1e3],mit_rv_pc:[.796,2.09,6.67,17.4,44.7,79.2,157,257],ohne_rv_pc:[20.3,59,191,505,1400,2470,4540,6900]};function Rf(e,t){let n=Math.abs(e)/1e6,r=Lf.zeit_myr,i=t?Lf.mit_rv_pc:Lf.ohne_rv_pc;if(n<=r[0])return i[0]*n/r[0];let a=Math.min(r.findIndex(e=>e>=n)<0?r.length-1:r.findIndex(e=>e>=n),r.length-1),o=Math.min((Math.log(n)-Math.log(r[a-1]))/(Math.log(r[a])-Math.log(r[a-1])),1);return Math.exp(Math.log(i[a-1])+o*(Math.log(i[a])-Math.log(i[a-1])))}var zf={nah:{max:3e5,standard:1e4,einheit:1,schritt:500,tempi:[[2e3,K(`zeit.tempoNah`,{n:Y(2e3)})],[1e4,K(`zeit.tempoNah`,{n:Y(1e4)})],[4e4,K(`zeit.tempoNah`,{n:Y(4e4)})]],skala:[`−${Y(3e5)}`,`−${Y(15e4)}`,`0`,`+${Y(15e4)}`,`+${Y(3e5)}`],bezug:K(`zeit.bezugNah`)},kosmisch:{max:1e9,standard:1e7,einheit:1e6,schritt:1,tempi:[[1e6,K(`zeit.tempoMio`,{n:1})],[1e7,K(`zeit.tempoMio`,{n:10})],[5e7,K(`zeit.tempoMio`,{n:50})]],skala:[K(`zeit.skalaMrd`,{v:`−1`}),K(`zeit.skalaMio`,{v:`−500`}),`0`,K(`zeit.skalaMio`,{v:`+500`}),K(`zeit.skalaMrd`,{v:`+1`})],bezug:K(`zeit.bezugKosmisch`)}},Bf=class{karte;regler=q(`#zeit`);spielt=!1;letztesBild=performance.now();hinweisNah=``;modus=`nah`;constructor(e){this.karte=e,this.regler.addEventListener(`input`,()=>this.setzeZeit(Number(this.regler.value)*zf[this.modus].einheit)),q(`#zeit-hinweis`).addEventListener(`click`,()=>{this.modus===`kosmisch`&&Cu(K(`zeit.hinweisKosmisch`),!1,14e3)}),Su(`[data-zeitmodus]`).forEach(e=>e.addEventListener(`click`,()=>this.setzeModus(e.dataset.zeitmodus))),q(`#zeit-play`).addEventListener(`click`,()=>this.spiele(!this.spielt)),q(`#zeit-null`).addEventListener(`click`,()=>{this.spiele(!1),this.setzeZeit(0)}),q(`#zeit-kamera`).addEventListener(`change`,t=>e.setzeKameraAnker(t.target.value)),this.setzeModus(`nah`),requestAnimationFrame(e=>this.schleife(e))}setzeZeit(e){let{max:t,einheit:n}=zf[this.modus];e=Math.max(-t,Math.min(t,e||0)),this.karte.setzeZeit(e),this.regler.value=String(e/n),wu(this.regler),q(`#zeit-wert`).textContent=Ou(e),this.modus===`kosmisch`&&(q(`#zeit-bezug`).textContent=this.genauigkeit(e))}genauigkeit(e){if(Math.abs(e)<1e6)return zf.kosmisch.bezug;let t=t=>{let n=Rf(e,t);return n<1e3?`${Y(Number(n.toPrecision(2)))} pc`:`${J(n/1e3,1)} kpc`};return K(`zeit.genauigkeit`,{mit:t(!0),ohne:t(!1)})}setzeModus(e){this.modus=e;let t=zf[e],n=t.max/t.einheit;this.karte.setzeZeitModus(e),Su(`[data-zeitmodus]`).forEach(t=>t.classList.toggle(`aktiv`,t.dataset.zeitmodus===e)),q(`#zeitleiste`).classList.toggle(`kosmisch`,e===`kosmisch`),Object.assign(this.regler,{min:String(-n),max:String(n),step:String(t.schritt)}),q(`#zeit-tempo`).innerHTML=t.tempi.map(([e,n])=>`<option value="${e}" ${e===t.standard?`selected`:``}>${n}</option>`).join(``),q(`#zeit-skala`).innerHTML=t.skala.map(e=>`<span>${e}</span>`).join(``),q(`#zeit-bezug`).textContent=t.bezug,this.spiele(!1),this.setzeZeit(0),this.zeigeHinweis()}spiele(e){this.spielt=e,q(`#zeit-play`).classList.toggle(`spielt`,e)}schalteUm(){this.spiele(!this.spielt)}setzeOhneRv(e){this.hinweisNah=K(`zeit.hinweisNah`,{p:e}),this.zeigeHinweis()}zeigeHinweis(){let e=q(`#zeit-hinweis`),t=this.modus===`kosmisch`;e.textContent=t?K(`zeit.hinweisKosmischKurz`):this.hinweisNah,e.title=t?K(`zeit.hinweisKosmisch`):this.hinweisNah}schleife(e){let t=Math.min((e-this.letztesBild)/1e3,.5);if(this.letztesBild=e,this.spielt){let e=this.karte.zeitJahre+Number(q(`#zeit-tempo`).value)*t;Math.abs(e)>=zf[this.modus].max&&this.spiele(!1),this.setzeZeit(e)}requestAnimationFrame(e=>this.schleife(e))}};function Vf(e,t,n,r){e.innerHTML=`<h3>${K(`gr.titel`)}</h3>
    <p class="kleingedruckt">${K(`gr.einleitung`)}</p>
    <div class="paar">
      <label>${K(`gr.umkreis`)}<input data-gr="radius" type="number" min="5" max="${n.standard.max_radius_pc}" step="5" value="${n.standard.radius_pc}" /></label>
    </div>
    <button class="knopf breit haupt" data-gr="los">${K(`gr.finden`)}</button>
    <div data-gr="ergebnis"></div>`;let i=e.querySelector(`[data-gr="ergebnis"]`),a=e.querySelector(`[data-gr="los"]`);a.addEventListener(`click`,async()=>{a.disabled=!0;let o=Date.now(),s=Number(e.querySelector(`[data-gr="radius"]`).value);try{let e=await n.suche(s);for(;e.status===`rechnet`&&n.aktiv();)i.innerHTML=`<div class="lade-text">${K(`gr.rechnet`,{s:Math.round((Date.now()-o)/1e3)})}</div>`,await new Promise(e=>setTimeout(e,1500)),e=await n.suche(s);if(!n.aktiv())return;if(e.status===`fehler`)throw Error(e.meldung??K(`gr.fehler`));Uf(i,t,e,r)}catch(e){i.innerHTML=`<div class="hinweis">${X(e.message)}</div>`}finally{a.disabled=!1}})}function Hf(e){let t=typeof e.cst_sigma==`number`?J(e.cst_sigma,1):`–`,n=typeof e.sichere_mitglieder==`number`?Y(e.sichere_mitglieder):`–`;return K(`gr.zeile`,{n:Y(e.anzahl),sicher:n,d:J(e.entfernung_pc,0),r:J(e.r50_pc,1),s:J(e.streuung_kms,2),sig:t,k:J(e.kontrast,1)})}function Uf(e,t,n,r){let i=n.gruppen??[],a=vf(t,i.flatMap(e=>e.mitglieder)),o=i.map(e=>e.mitglieder.map(e=>a.get(e)).filter(e=>e!==void 0)),s=i.some(e=>!e.bekannt);e.innerHTML=`
    <div class="treffer-karte" style="color:${i.length&&(n.zufall_gruppen??0)===0?`var(--ok)`:`var(--text-2)`}">
      <div class="t">${K(`gr.anzahl`,{n:Y(i.length)})}<span class="mono">${K(`gr.zufall`,{n:Y(n.zufall_gruppen??0)})}</span></div>
      <p>${K(`gr.zusammenfassung`,{geprueft:Y(n.geprueft??0),r:J(n.radius_pc,0),verworfen:Y(n.verworfen??0)})}</p>
      ${(n.radius_effektiv_pc??0)<(n.radius_pc??0)?`<p><b>${K(`gr.verkleinert`,{r:J(n.radius_effektiv_pc,1)})}</b></p>`:``}
      <p>${i.length===0?K(`gr.keine`):(n.zufall_gruppen??0)>0?K(`gr.zufallHinweis`,{n:Y(n.zufall_gruppen??0)}):K(`gr.zufallNull`)}</p>
    </div>
    ${i.length>1?`<button class="knopf breit" data-gr="alle">${K(`gr.alle`)}</button>`:``}
    <div class="liste">${i.map((e,t)=>`
      <div class="zeile" data-n="${t}"><span class="id">${e.bekannt?X(K(`gr.bekannt`,{name:e.bekannt})):`<b>${K(`gr.unbekannt`)}</b>`}</span>
        <span class="neben">${Hf(e)}${e.v_raum?`<br>${K(`gr.raum`,{u:J(e.v_raum[0],1),v:J(e.v_raum[1],1),w:J(e.v_raum[2],1)})}`:``}</span></div>`).join(``)}</div>
    ${s?`<p class="kleingedruckt">${K(`gr.unbekanntHinweis`)}</p>`:``}
    <p class="kleingedruckt">${K(`gr.legende`,{s:J(n.rechenzeit_s,1)})}</p>`;let c=e=>r.hebeHervor(e.length?new Set(e):null);e.querySelectorAll(`[data-n]`).forEach(t=>t.addEventListener(`click`,()=>{let n=Number(t.dataset.n),a=i[n];e.querySelectorAll(`.zeile`).forEach(e=>e.classList.toggle(`aktiv`,e===t)),c(o[n]),r.zeigeOrt(a.mitte,a.bekannt??K(`gr.unbekannt`),Math.max(8*a.r50_pc,20))})),e.querySelector(`[data-gr="alle"]`)?.addEventListener(`click`,()=>c(o.flat())),i.length&&(e.querySelector(`[data-n="0"]`).click(),c(o.flat()))}var Wf=-.6,Gf=-3,Kf=15e4,qf=4e4,Jf=class{canvas;ctx;daten=null;farbeVon=()=>`#fff`;gruppe=null;hintergrund=null;auswahl=-1;rechteck=null;rand={links:34,rechts:8,oben:8,unten:24};onWaehle=()=>{};onBereich=()=>{};constructor(e){this.canvas=e,this.ctx=e.getContext(`2d`),this.verbindeMaus(),new ResizeObserver(()=>{this.vorzeichnen(),this.zeichne()}).observe(e)}setzeDaten(e,t){this.gruppe=null,this.daten=e,this.farbeVon=t,this.rechteck=null,this.vorzeichnen(),this.zeichne()}setzeAuswahl(e){this.auswahl=e,this.zeichne()}setzeHervorhebung(e){this.gruppe=e,this.zeichne()}bereichLoeschen(){this.rechteck=null,this.zeichne(),this.onBereich(null)}get b(){return this.canvas.clientWidth}get h(){return this.canvas.clientHeight}xVon(e){let t=this.rand;return t.links+(e-Wf)/5.199999999999999*(this.b-t.links-t.rechts)}yVon(e){let t=this.rand;return t.oben+(e-Gf)/20*(this.h-t.oben-t.unten)}vorzeichnen(){let e=Math.min(window.devicePixelRatio,2);if(this.canvas.width=Math.max(1,this.b*e),this.canvas.height=Math.max(1,this.h*e),!this.daten)return;let t=document.createElement(`canvas`);t.width=this.canvas.width,t.height=this.canvas.height;let n=t.getContext(`2d`);n.scale(e,e),n.strokeStyle=`rgba(160,170,185,0.10)`,n.fillStyle=`rgba(150,160,175,0.7)`,n.font=`10px 'IBM Plex Mono', monospace`,n.lineWidth=1;for(let e=0;e<=4;e++){let t=this.xVon(e);n.beginPath(),n.moveTo(t,this.rand.oben),n.lineTo(t,this.h-this.rand.unten),n.stroke(),e<4&&n.fillText(String(e),t-3,this.h-8)}for(let e=0;e<=15;e+=5){let t=this.yVon(e);n.beginPath(),n.moveTo(this.rand.links,t),n.lineTo(this.b-this.rand.rechts,t),n.stroke(),n.fillText(String(e),6,t+3)}n.fillText(`BP−RP →`,this.b-58,this.h-8);let r=this.daten,i=[];n.globalAlpha=.55;let a=Math.max(1,Math.ceil(r.anzahl/Kf));for(let e=0;e<r.anzahl;e++){let t=r.bp_rp[e],o=r.abs_g[e];Number.isFinite(t)&&Number.isFinite(o)&&(r.flags[e]&13?i.push(e):e%a||(n.fillStyle=this.farbeVon(e),n.fillRect(this.xVon(t),this.yVon(o),1.2,1.2)))}n.globalAlpha=1;let o=Math.max(1,Math.ceil(i.length/qf));for(let e=0;e<i.length;e+=o){let t=i[e];n.fillStyle=this.farbeVon(t),n.beginPath(),n.arc(this.xVon(r.bp_rp[t]),this.yVon(r.abs_g[t]),2.1,0,Math.PI*2),n.fill()}this.hintergrund=t}zeichne(){let e=this.ctx,t=this.canvas.width/Math.max(1,this.b);if(e.setTransform(1,0,0,1,0,0),e.clearRect(0,0,this.canvas.width,this.canvas.height),this.hintergrund&&(e.globalAlpha=this.gruppe?.3:1,e.drawImage(this.hintergrund,0,0),e.globalAlpha=1),e.scale(t,t),this.gruppe&&this.daten){e.fillStyle=`#f2a93b`;let t=Math.max(1,Math.ceil(this.gruppe.size/2e4)),n=0;for(let r of this.gruppe){if(n++%t)continue;let i=this.daten.bp_rp[r],a=this.daten.abs_g[r];Number.isFinite(i)&&Number.isFinite(a)&&e.fillRect(this.xVon(i)-1,this.yVon(a)-1,2.2,2.2)}}if(this.rechteck){let{x0:t,y0:n,x1:r,y1:i}=this.rechteck;e.fillStyle=`rgba(242,169,59,0.08)`,e.strokeStyle=`rgba(242,169,59,0.9)`,e.setLineDash([4,3]),e.fillRect(Math.min(t,r),Math.min(n,i),Math.abs(r-t),Math.abs(i-n)),e.strokeRect(Math.min(t,r),Math.min(n,i),Math.abs(r-t),Math.abs(i-n)),e.setLineDash([])}let n=this.daten;if(n&&this.auswahl>=0&&Number.isFinite(n.bp_rp[this.auswahl])&&Number.isFinite(n.abs_g[this.auswahl])){let t=this.xVon(n.bp_rp[this.auswahl]),r=this.yVon(n.abs_g[this.auswahl]);e.strokeStyle=`#5ec8e5`,e.lineWidth=1.5,e.beginPath(),e.arc(t,r,6,0,Math.PI*2),e.stroke(),e.beginPath(),e.moveTo(t-12,r),e.lineTo(t-8,r),e.moveTo(t+8,r),e.lineTo(t+12,r),e.moveTo(t,r-12),e.lineTo(t,r-8),e.moveTo(t,r+8),e.lineTo(t,r+12),e.stroke()}}verbindeMaus(){let e=null,t=e=>{let t=this.canvas.getBoundingClientRect();return{x:e.clientX-t.left,y:e.clientY-t.top}};this.canvas.addEventListener(`pointerdown`,n=>{e=t(n),this.canvas.setPointerCapture(n.pointerId)}),this.canvas.addEventListener(`pointermove`,n=>{if(!e)return;let r=t(n);Math.hypot(r.x-e.x,r.y-e.y)>4&&(this.rechteck={x0:e.x,y0:e.y,x1:r.x,y1:r.y},this.zeichne())}),this.canvas.addEventListener(`pointerup`,n=>{if(!e)return;let r=t(n);this.rechteck?this.bereichAuswerten():this.klick(r.x,r.y),e=null})}klick(e,t){let n=this.daten;if(!n)return;let r=-1,i=64;for(let a=0;a<n.anzahl;a++){let o=n.bp_rp[a],s=n.abs_g[a];if(!Number.isFinite(o)||!Number.isFinite(s))continue;let c=this.xVon(o)-e,l=this.yVon(s)-t,u=c*c+l*l-(n.flags[a]?12:0);u<i&&(i=u,r=a)}r>=0&&this.onWaehle(r)}bereichAuswerten(){let e=this.daten;if(!e||!this.rechteck)return;let{x0:t,y0:n,x1:r,y1:i}=this.rechteck,[a,o]=[Math.min(t,r),Math.max(t,r)],[s,c]=[Math.min(n,i),Math.max(n,i)],l=new Set;for(let t=0;t<e.anzahl;t++){let n=e.bp_rp[t],r=e.abs_g[t];if(!Number.isFinite(n)||!Number.isFinite(r))continue;let i=this.xVon(n),u=this.yVon(r);i>=a&&i<=o&&u>=s&&u<=c&&l.add(t)}this.onBereich(l)}},Yf={type:`change`},Xf={type:`start`},Zf={type:`end`},Qf=new ui,$f=new Vr,ep=Math.cos(70*Mt.DEG2RAD),tp=new V,np=2*Math.PI,rp={NONE:-1,ROTATE:0,DOLLY:1,PAN:2,TOUCH_ROTATE:3,TOUCH_PAN:4,TOUCH_DOLLY_PAN:5,TOUCH_DOLLY_ROTATE:6},ip=1e-6,ap=class extends yo{constructor(n,r=null){super(n,r),this.state=rp.NONE,this.target=new V,this.cursor=new V,this.minDistance=0,this.maxDistance=1/0,this.minZoom=0,this.maxZoom=1/0,this.minTargetRadius=0,this.maxTargetRadius=1/0,this.minPolarAngle=0,this.maxPolarAngle=Math.PI,this.minAzimuthAngle=-1/0,this.maxAzimuthAngle=1/0,this.enableDamping=!1,this.dampingFactor=.05,this.enableZoom=!0,this.zoomSpeed=1,this.enableRotate=!0,this.rotateSpeed=1,this.keyRotateSpeed=1,this.enablePan=!0,this.panSpeed=1,this.screenSpacePanning=!0,this.keyPanSpeed=7,this.zoomToCursor=!1,this.autoRotate=!1,this.autoRotateSpeed=2,this.keys={LEFT:`ArrowLeft`,UP:`ArrowUp`,RIGHT:`ArrowRight`,BOTTOM:`ArrowDown`},this.mouseButtons={LEFT:e.ROTATE,MIDDLE:e.DOLLY,RIGHT:e.PAN},this.touches={ONE:t.ROTATE,TWO:t.DOLLY_PAN},this.target0=this.target.clone(),this.position0=this.object.position.clone(),this.zoom0=this.object.zoom,this._cursorStyle=`auto`,this._domElementKeyEvents=null,this._lastPosition=new V,this._lastQuaternion=new Nt,this._lastTargetPosition=new V,this._quat=new Nt().setFromUnitVectors(n.up,new V(0,1,0)),this._quatInverse=this._quat.clone().invert(),this._spherical=new vo,this._sphericalDelta=new vo,this._scale=1,this._panOffset=new V,this._rotateStart=new B,this._rotateEnd=new B,this._rotateDelta=new B,this._panStart=new B,this._panEnd=new B,this._panDelta=new B,this._dollyStart=new B,this._dollyEnd=new B,this._dollyDelta=new B,this._dollyDirection=new V,this._mouse=new B,this._performCursorZoom=!1,this._pointers=[],this._pointerPositions={},this._controlActive=!1,this._onPointerMove=sp.bind(this),this._onPointerDown=op.bind(this),this._onPointerUp=cp.bind(this),this._onContextMenu=hp.bind(this),this._onMouseWheel=dp.bind(this),this._onKeyDown=fp.bind(this),this._onTouchStart=pp.bind(this),this._onTouchMove=mp.bind(this),this._onMouseDown=lp.bind(this),this._onMouseMove=up.bind(this),this._interceptControlDown=gp.bind(this),this._interceptControlUp=_p.bind(this),this.domElement!==null&&this.connect(this.domElement),this.update()}set cursorStyle(e){this._cursorStyle=e,e===`grab`?this.domElement.style.cursor=`grab`:this.domElement.style.cursor=`auto`}get cursorStyle(){return this._cursorStyle}connect(e){super.connect(e),this.domElement.addEventListener(`pointerdown`,this._onPointerDown),this.domElement.addEventListener(`pointercancel`,this._onPointerUp),this.domElement.addEventListener(`contextmenu`,this._onContextMenu),this.domElement.addEventListener(`wheel`,this._onMouseWheel,{passive:!1}),this.domElement.ownerDocument.addEventListener(`keydown`,this._interceptControlDown,{passive:!0,capture:!0}),this.domElement.style.touchAction=`none`}disconnect(){this.state=rp.NONE,this.domElement.removeEventListener(`pointerdown`,this._onPointerDown),this.domElement.ownerDocument.removeEventListener(`pointermove`,this._onPointerMove),this.domElement.ownerDocument.removeEventListener(`pointerup`,this._onPointerUp),this.domElement.removeEventListener(`pointercancel`,this._onPointerUp),this.domElement.removeEventListener(`wheel`,this._onMouseWheel),this.domElement.removeEventListener(`contextmenu`,this._onContextMenu),this.stopListenToKeyEvents(),this.domElement.ownerDocument.removeEventListener(`keydown`,this._interceptControlDown,{capture:!0}),this.domElement.ownerDocument.removeEventListener(`keyup`,this._interceptControlUp,{capture:!0}),this._controlActive=!1,this._pointers.length=0,this._pointerPositions={},this.domElement.style.touchAction=``,this.domElement.style.cursor=`auto`}dispose(){this.disconnect()}getPolarAngle(){return this._spherical.phi}getAzimuthalAngle(){return this._spherical.theta}getDistance(){return this.object.position.distanceTo(this.target)}listenToKeyEvents(e){e.addEventListener(`keydown`,this._onKeyDown),this._domElementKeyEvents=e}stopListenToKeyEvents(){this._domElementKeyEvents!==null&&(this._domElementKeyEvents.removeEventListener(`keydown`,this._onKeyDown),this._domElementKeyEvents=null)}saveState(){this.target0.copy(this.target),this.position0.copy(this.object.position),this.zoom0=this.object.zoom}reset(){this.target.copy(this.target0),this.object.position.copy(this.position0),this.object.zoom=this.zoom0,this.object.updateProjectionMatrix(),this.dispatchEvent(Yf),this.update(),this.state=rp.NONE}pan(e,t){this._pan(e,t),this.update()}dollyIn(e){this._dollyIn(e),this.update()}dollyOut(e){this._dollyOut(e),this.update()}rotateLeft(e){this._rotateLeft(e),this.update()}rotateUp(e){this._rotateUp(e),this.update()}update(e=null){let t=this.object.position;tp.copy(t).sub(this.target),tp.applyQuaternion(this._quat),this._spherical.setFromVector3(tp),this.autoRotate&&this.state===rp.NONE&&this._rotateLeft(this._getAutoRotationAngle(e)),this.enableDamping?(this._spherical.theta+=this._sphericalDelta.theta*this.dampingFactor,this._spherical.phi+=this._sphericalDelta.phi*this.dampingFactor):(this._spherical.theta+=this._sphericalDelta.theta,this._spherical.phi+=this._sphericalDelta.phi);let n=this.minAzimuthAngle,r=this.maxAzimuthAngle;isFinite(n)&&isFinite(r)&&(n<-Math.PI?n+=np:n>Math.PI&&(n-=np),r<-Math.PI?r+=np:r>Math.PI&&(r-=np),n<=r?this._spherical.theta=Math.max(n,Math.min(r,this._spherical.theta)):this._spherical.theta=this._spherical.theta>(n+r)/2?Math.max(n,this._spherical.theta):Math.min(r,this._spherical.theta)),this._spherical.phi=Math.max(this.minPolarAngle,Math.min(this.maxPolarAngle,this._spherical.phi)),this._spherical.makeSafe(),this.enableDamping===!0?this.target.addScaledVector(this._panOffset,this.dampingFactor):this.target.add(this._panOffset),this.target.sub(this.cursor),this.target.clampLength(this.minTargetRadius,this.maxTargetRadius),this.target.add(this.cursor);let i=!1;if(this.zoomToCursor&&this._performCursorZoom||this.object.isOrthographicCamera)this._spherical.radius=this._clampDistance(this._spherical.radius);else{let e=this._spherical.radius;this._spherical.radius=this._clampDistance(this._spherical.radius*this._scale),i=e!=this._spherical.radius}if(tp.setFromSpherical(this._spherical),tp.applyQuaternion(this._quatInverse),t.copy(this.target).add(tp),this.object.lookAt(this.target),this.enableDamping===!0?(this._sphericalDelta.theta*=1-this.dampingFactor,this._sphericalDelta.phi*=1-this.dampingFactor,this._panOffset.multiplyScalar(1-this.dampingFactor)):(this._sphericalDelta.set(0,0,0),this._panOffset.set(0,0,0)),this.zoomToCursor&&this._performCursorZoom){let e=null;if(this.object.isPerspectiveCamera){let t=tp.length();e=this._clampDistance(t*this._scale);let n=t-e;this.object.position.addScaledVector(this._dollyDirection,n),this.object.updateMatrixWorld(),i=!!n}else if(this.object.isOrthographicCamera){let t=new V(this._mouse.x,this._mouse.y,0);t.unproject(this.object);let n=this.object.zoom;this.object.zoom=Math.max(this.minZoom,Math.min(this.maxZoom,this.object.zoom/this._scale)),this.object.updateProjectionMatrix(),i=n!==this.object.zoom;let r=new V(this._mouse.x,this._mouse.y,0);r.unproject(this.object),this.object.position.sub(r).add(t),this.object.updateMatrixWorld(),e=tp.length()}else console.warn(`WARNING: OrbitControls.js encountered an unknown camera type - zoom to cursor disabled.`),this.zoomToCursor=!1;e!==null&&(this.screenSpacePanning?this.target.set(0,0,-1).transformDirection(this.object.matrix).multiplyScalar(e).add(this.object.position):(Qf.origin.copy(this.object.position),Qf.direction.set(0,0,-1).transformDirection(this.object.matrix),Math.abs(this.object.up.dot(Qf.direction))<ep?this.object.lookAt(this.target):($f.setFromNormalAndCoplanarPoint(this.object.up,this.target),Qf.intersectPlane($f,this.target))))}else if(this.object.isOrthographicCamera){let e=this.object.zoom;this.object.zoom=Math.max(this.minZoom,Math.min(this.maxZoom,this.object.zoom/this._scale)),e!==this.object.zoom&&(this.object.updateProjectionMatrix(),i=!0)}return this._scale=1,this._performCursorZoom=!1,i||this._lastPosition.distanceToSquared(this.object.position)>ip||8*(1-this._lastQuaternion.dot(this.object.quaternion))>ip||this._lastTargetPosition.distanceToSquared(this.target)>ip?(this.dispatchEvent(Yf),this._lastPosition.copy(this.object.position),this._lastQuaternion.copy(this.object.quaternion),this._lastTargetPosition.copy(this.target),!0):!1}_getAutoRotationAngle(e){return e===null?np/60/60*this.autoRotateSpeed:np/60*this.autoRotateSpeed*e}_getZoomScale(e){let t=Math.abs(e*.01);return .95**(this.zoomSpeed*t)}_rotateLeft(e){this._sphericalDelta.theta-=e}_rotateUp(e){this._sphericalDelta.phi-=e}_panLeft(e,t){tp.setFromMatrixColumn(t,0),tp.multiplyScalar(-e),this._panOffset.add(tp)}_panUp(e,t){this.screenSpacePanning===!0?tp.setFromMatrixColumn(t,1):(tp.setFromMatrixColumn(t,0),tp.crossVectors(this.object.up,tp)),tp.multiplyScalar(e),this._panOffset.add(tp)}_pan(e,t){let n=this.domElement;if(this.object.isPerspectiveCamera){let r=this.object.position;tp.copy(r).sub(this.target);let i=tp.length();i*=Math.tan(this.object.fov/2*Math.PI/180),this._panLeft(2*e*i/n.clientHeight,this.object.matrix),this._panUp(2*t*i/n.clientHeight,this.object.matrix)}else this.object.isOrthographicCamera?(this._panLeft(e*(this.object.right-this.object.left)/this.object.zoom/n.clientWidth,this.object.matrix),this._panUp(t*(this.object.top-this.object.bottom)/this.object.zoom/n.clientHeight,this.object.matrix)):(console.warn(`WARNING: OrbitControls.js encountered an unknown camera type - pan disabled.`),this.enablePan=!1)}_dollyOut(e){this.object.isPerspectiveCamera||this.object.isOrthographicCamera?this._scale/=e:(console.warn(`WARNING: OrbitControls.js encountered an unknown camera type - dolly/zoom disabled.`),this.enableZoom=!1)}_dollyIn(e){this.object.isPerspectiveCamera||this.object.isOrthographicCamera?this._scale*=e:(console.warn(`WARNING: OrbitControls.js encountered an unknown camera type - dolly/zoom disabled.`),this.enableZoom=!1)}_updateZoomParameters(e,t){if(!this.zoomToCursor)return;this._performCursorZoom=!0;let n=this.domElement.getBoundingClientRect(),r=e-n.left,i=t-n.top,a=n.width,o=n.height;this._mouse.x=r/a*2-1,this._mouse.y=-(i/o)*2+1,this._dollyDirection.set(this._mouse.x,this._mouse.y,1).unproject(this.object).sub(this.object.position).normalize()}_clampDistance(e){return Math.max(this.minDistance,Math.min(this.maxDistance,e))}_handleMouseDownRotate(e){this._rotateStart.set(e.clientX,e.clientY)}_handleMouseDownDolly(e){this._updateZoomParameters(e.clientX,e.clientY),this._dollyStart.set(e.clientX,e.clientY)}_handleMouseDownPan(e){this._panStart.set(e.clientX,e.clientY)}_handleMouseMoveRotate(e){this._rotateEnd.set(e.clientX,e.clientY),this._rotateDelta.subVectors(this._rotateEnd,this._rotateStart).multiplyScalar(this.rotateSpeed);let t=this.domElement;this._rotateLeft(np*this._rotateDelta.x/t.clientHeight),this._rotateUp(np*this._rotateDelta.y/t.clientHeight),this._rotateStart.copy(this._rotateEnd),this.update()}_handleMouseMoveDolly(e){this._dollyEnd.set(e.clientX,e.clientY),this._dollyDelta.subVectors(this._dollyEnd,this._dollyStart),this._dollyDelta.y>0?this._dollyOut(this._getZoomScale(this._dollyDelta.y)):this._dollyDelta.y<0&&this._dollyIn(this._getZoomScale(this._dollyDelta.y)),this._dollyStart.copy(this._dollyEnd),this.zoomToCursor&&(this._performCursorZoom=!0,this._dollyDirection.set(this._mouse.x,this._mouse.y,1).unproject(this.object).sub(this.object.position).normalize()),this.update()}_handleMouseMovePan(e){this._panEnd.set(e.clientX,e.clientY),this._panDelta.subVectors(this._panEnd,this._panStart).multiplyScalar(this.panSpeed),this._pan(this._panDelta.x,this._panDelta.y),this._panStart.copy(this._panEnd),this.update()}_handleMouseWheel(e){this._updateZoomParameters(e.clientX,e.clientY),e.deltaY<0?this._dollyIn(this._getZoomScale(e.deltaY)):e.deltaY>0&&this._dollyOut(this._getZoomScale(e.deltaY)),this.update()}_handleKeyDown(e){let t=!1;switch(e.code){case this.keys.UP:e.ctrlKey||e.metaKey||e.shiftKey?this.enableRotate&&this._rotateUp(np*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(0,this.keyPanSpeed),t=!0;break;case this.keys.BOTTOM:e.ctrlKey||e.metaKey||e.shiftKey?this.enableRotate&&this._rotateUp(-np*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(0,-this.keyPanSpeed),t=!0;break;case this.keys.LEFT:e.ctrlKey||e.metaKey||e.shiftKey?this.enableRotate&&this._rotateLeft(np*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(this.keyPanSpeed,0),t=!0;break;case this.keys.RIGHT:e.ctrlKey||e.metaKey||e.shiftKey?this.enableRotate&&this._rotateLeft(-np*this.keyRotateSpeed/this.domElement.clientHeight):this.enablePan&&this._pan(-this.keyPanSpeed,0),t=!0}t&&(e.preventDefault(),this.update())}_handleTouchStartRotate(e){if(this._pointers.length===1)this._rotateStart.set(e.pageX,e.pageY);else{let t=this._getSecondPointerPosition(e),n=.5*(e.pageX+t.x),r=.5*(e.pageY+t.y);this._rotateStart.set(n,r)}}_handleTouchStartPan(e){if(this._pointers.length===1)this._panStart.set(e.pageX,e.pageY);else{let t=this._getSecondPointerPosition(e),n=.5*(e.pageX+t.x),r=.5*(e.pageY+t.y);this._panStart.set(n,r)}}_handleTouchStartDolly(e){let t=this._getSecondPointerPosition(e),n=e.pageX-t.x,r=e.pageY-t.y,i=Math.sqrt(n*n+r*r);this._dollyStart.set(0,i)}_handleTouchStartDollyPan(e){this.enableZoom&&this._handleTouchStartDolly(e),this.enablePan&&this._handleTouchStartPan(e)}_handleTouchStartDollyRotate(e){this.enableZoom&&this._handleTouchStartDolly(e),this.enableRotate&&this._handleTouchStartRotate(e)}_handleTouchMoveRotate(e){if(this._pointers.length==1)this._rotateEnd.set(e.pageX,e.pageY);else{let t=this._getSecondPointerPosition(e),n=.5*(e.pageX+t.x),r=.5*(e.pageY+t.y);this._rotateEnd.set(n,r)}this._rotateDelta.subVectors(this._rotateEnd,this._rotateStart).multiplyScalar(this.rotateSpeed);let t=this.domElement;this._rotateLeft(np*this._rotateDelta.x/t.clientHeight),this._rotateUp(np*this._rotateDelta.y/t.clientHeight),this._rotateStart.copy(this._rotateEnd)}_handleTouchMovePan(e){if(this._pointers.length===1)this._panEnd.set(e.pageX,e.pageY);else{let t=this._getSecondPointerPosition(e),n=.5*(e.pageX+t.x),r=.5*(e.pageY+t.y);this._panEnd.set(n,r)}this._panDelta.subVectors(this._panEnd,this._panStart).multiplyScalar(this.panSpeed),this._pan(this._panDelta.x,this._panDelta.y),this._panStart.copy(this._panEnd)}_handleTouchMoveDolly(e){let t=this._getSecondPointerPosition(e),n=e.pageX-t.x,r=e.pageY-t.y,i=Math.sqrt(n*n+r*r);this._dollyEnd.set(0,i),this._dollyDelta.set(0,(this._dollyEnd.y/this._dollyStart.y)**+this.zoomSpeed),this._dollyOut(this._dollyDelta.y),this._dollyStart.copy(this._dollyEnd);let a=(e.pageX+t.x)*.5,o=(e.pageY+t.y)*.5;this._updateZoomParameters(a,o)}_handleTouchMoveDollyPan(e){this.enableZoom&&this._handleTouchMoveDolly(e),this.enablePan&&this._handleTouchMovePan(e)}_handleTouchMoveDollyRotate(e){this.enableZoom&&this._handleTouchMoveDolly(e),this.enableRotate&&this._handleTouchMoveRotate(e)}_addPointer(e){this._pointers.push(e.pointerId)}_removePointer(e){delete this._pointerPositions[e.pointerId];for(let t=0;t<this._pointers.length;t++)if(this._pointers[t]==e.pointerId){this._pointers.splice(t,1);return}}_isTrackingPointer(e){for(let t=0;t<this._pointers.length;t++)if(this._pointers[t]==e.pointerId)return!0;return!1}_trackPointer(e){let t=this._pointerPositions[e.pointerId];t===void 0&&(t=new B,this._pointerPositions[e.pointerId]=t),t.set(e.pageX,e.pageY)}_getSecondPointerPosition(e){let t=e.pointerId===this._pointers[0]?this._pointers[1]:this._pointers[0];return this._pointerPositions[t]}_customWheelEvent(e){let t=e.deltaMode,n={clientX:e.clientX,clientY:e.clientY,deltaY:e.deltaY};switch(t){case 1:n.deltaY*=16;break;case 2:n.deltaY*=100}return e.ctrlKey&&!this._controlActive&&(n.deltaY*=10),n}};function op(e){this.enabled!==!1&&(this._pointers.length===0&&(this.domElement.setPointerCapture(e.pointerId),this.domElement.ownerDocument.addEventListener(`pointermove`,this._onPointerMove),this.domElement.ownerDocument.addEventListener(`pointerup`,this._onPointerUp)),this._isTrackingPointer(e)||(this._addPointer(e),e.pointerType===`touch`?this._onTouchStart(e):this._onMouseDown(e),this._cursorStyle===`grab`&&(this.domElement.style.cursor=`grabbing`)))}function sp(e){this.enabled!==!1&&(e.pointerType===`touch`?this._onTouchMove(e):this._onMouseMove(e))}function cp(e){switch(this._removePointer(e),this._pointers.length){case 0:this.domElement.releasePointerCapture(e.pointerId),this.domElement.ownerDocument.removeEventListener(`pointermove`,this._onPointerMove),this.domElement.ownerDocument.removeEventListener(`pointerup`,this._onPointerUp),this.dispatchEvent(Zf),this.state=rp.NONE,this._cursorStyle===`grab`&&(this.domElement.style.cursor=`grab`);break;case 1:let t=this._pointers[0],n=this._pointerPositions[t];this._onTouchStart({pointerId:t,pageX:n.x,pageY:n.y})}}function lp(t){let n;switch(t.button){case 0:n=this.mouseButtons.LEFT;break;case 1:n=this.mouseButtons.MIDDLE;break;case 2:n=this.mouseButtons.RIGHT;break;default:n=-1}switch(n){case e.DOLLY:if(this.enableZoom===!1)return;this._handleMouseDownDolly(t),this.state=rp.DOLLY;break;case e.ROTATE:if(t.ctrlKey||t.metaKey||t.shiftKey){if(this.enablePan===!1)return;this._handleMouseDownPan(t),this.state=rp.PAN}else{if(this.enableRotate===!1)return;this._handleMouseDownRotate(t),this.state=rp.ROTATE}break;case e.PAN:if(t.ctrlKey||t.metaKey||t.shiftKey){if(this.enableRotate===!1)return;this._handleMouseDownRotate(t),this.state=rp.ROTATE}else{if(this.enablePan===!1)return;this._handleMouseDownPan(t),this.state=rp.PAN}break;default:this.state=rp.NONE}this.state!==rp.NONE&&this.dispatchEvent(Xf)}function up(e){switch(this.state){case rp.ROTATE:if(this.enableRotate===!1)return;this._handleMouseMoveRotate(e);break;case rp.DOLLY:if(this.enableZoom===!1)return;this._handleMouseMoveDolly(e);break;case rp.PAN:if(this.enablePan===!1)return;this._handleMouseMovePan(e)}}function dp(e){this.enabled!==!1&&this.enableZoom!==!1&&this.state===rp.NONE&&(e.preventDefault(),this.dispatchEvent(Xf),this._handleMouseWheel(this._customWheelEvent(e)),this.dispatchEvent(Zf))}function fp(e){this.enabled!==!1&&this._handleKeyDown(e)}function pp(e){switch(this._trackPointer(e),this._pointers.length){case 1:switch(this.touches.ONE){case t.ROTATE:if(this.enableRotate===!1){this.state=rp.NONE;break}this._handleTouchStartRotate(e),this.state=rp.TOUCH_ROTATE;break;case t.PAN:if(this.enablePan===!1){this.state=rp.NONE;break}this._handleTouchStartPan(e),this.state=rp.TOUCH_PAN;break;default:this.state=rp.NONE}break;case 2:switch(this.touches.TWO){case t.DOLLY_PAN:if(this.enableZoom===!1&&this.enablePan===!1)return;this._handleTouchStartDollyPan(e),this.state=rp.TOUCH_DOLLY_PAN;break;case t.DOLLY_ROTATE:if(this.enableZoom===!1&&this.enableRotate===!1)return;this._handleTouchStartDollyRotate(e),this.state=rp.TOUCH_DOLLY_ROTATE;break;default:this.state=rp.NONE}break;default:this.state=rp.NONE}this.state!==rp.NONE&&this.dispatchEvent(Xf)}function mp(e){switch(this._trackPointer(e),this.state){case rp.TOUCH_ROTATE:if(this.enableRotate===!1)return;this._handleTouchMoveRotate(e),this.update();break;case rp.TOUCH_PAN:if(this.enablePan===!1)return;this._handleTouchMovePan(e),this.update();break;case rp.TOUCH_DOLLY_PAN:if(this.enableZoom===!1&&this.enablePan===!1)return;this._handleTouchMoveDollyPan(e),this.update();break;case rp.TOUCH_DOLLY_ROTATE:if(this.enableZoom===!1&&this.enableRotate===!1)return;this._handleTouchMoveDollyRotate(e),this.update();break;default:this.state=rp.NONE}}function hp(e){this.enabled!==!1&&e.preventDefault()}function gp(e){e.key===`Control`&&(this._controlActive=!0,this.domElement.ownerDocument.addEventListener(`keyup`,this._interceptControlUp,{passive:!0,capture:!0}))}function _p(e){e.key===`Control`&&(this._controlActive=!1,this.domElement.ownerDocument.removeEventListener(`keyup`,this._interceptControlUp,{passive:!0,capture:!0}))}var vp={name:`CopyShader`,uniforms:{tDiffuse:{value:null},opacity:{value:1}},vertexShader:`

		varying vec2 vUv;

		void main() {

			vUv = uv;
			gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

		}`,fragmentShader:`

		uniform float opacity;

		uniform sampler2D tDiffuse;

		varying vec2 vUv;

		void main() {

			vec4 texel = texture2D( tDiffuse, vUv );
			gl_FragColor = opacity * texel;


		}`},yp=class{constructor(){this.isPass=!0,this.enabled=!0,this.needsSwap=!0,this.clear=!1,this.renderToScreen=!1}setSize(){}render(){console.error(`THREE.Pass: .render() must be implemented in derived pass.`)}dispose(){}},bp=new Ja(-1,1,1,-1,0,1),xp=new class extends Nr{constructor(){super(),this.setAttribute(`position`,new xr([-1,3,0,-1,-1,0,3,-1,0],3)),this.setAttribute(`uv`,new xr([0,2,0,0,2,0],2))}},Sp=class{constructor(e){this._mesh=new Ci(xp,e)}dispose(){this._mesh.geometry.dispose()}render(e){e.render(this._mesh,bp)}get material(){return this._mesh.material}set material(e){this._mesh.material=e}},Cp=class extends yp{constructor(e,t=`tDiffuse`){super(),this.textureID=t,this.uniforms=null,this.material=null,e instanceof ga?(this.uniforms=e.uniforms,this.material=e):e&&(this.uniforms=pa.clone(e.uniforms),this.material=new ga({name:e.name===void 0?`unspecified`:e.name,defines:Object.assign({},e.defines),uniforms:this.uniforms,vertexShader:e.vertexShader,fragmentShader:e.fragmentShader})),this._fsQuad=new Sp(this.material)}render(e,t,n){this.uniforms[this.textureID]&&(this.uniforms[this.textureID].value=n.texture),this._fsQuad.material=this.material,this.renderToScreen?(e.setRenderTarget(null),this._fsQuad.render(e)):(e.setRenderTarget(t),this.clear&&e.clear(e.autoClearColor,e.autoClearDepth,e.autoClearStencil),this._fsQuad.render(e))}dispose(){this.material.dispose(),this._fsQuad.dispose()}},wp=class extends yp{constructor(e,t){super(),this.scene=e,this.camera=t,this.clear=!0,this.needsSwap=!1,this.inverse=!1}render(e,t,n){let r=e.getContext(),i=e.state;i.buffers.color.setMask(!1),i.buffers.depth.setMask(!1),i.buffers.color.setLocked(!0),i.buffers.depth.setLocked(!0);let a,o;this.inverse?(a=0,o=1):(a=1,o=0),i.buffers.stencil.setTest(!0),i.buffers.stencil.setOp(r.REPLACE,r.REPLACE,r.REPLACE),i.buffers.stencil.setFunc(r.ALWAYS,a,0xffffffff),i.buffers.stencil.setClear(o),i.buffers.stencil.setLocked(!0),e.setRenderTarget(n),this.clear&&e.clear(),e.render(this.scene,this.camera),e.setRenderTarget(t),this.clear&&e.clear(),e.render(this.scene,this.camera),i.buffers.color.setLocked(!1),i.buffers.depth.setLocked(!1),i.buffers.color.setMask(!0),i.buffers.depth.setMask(!0),i.buffers.stencil.setLocked(!1),i.buffers.stencil.setFunc(r.EQUAL,1,0xffffffff),i.buffers.stencil.setOp(r.KEEP,r.KEEP,r.KEEP),i.buffers.stencil.setLocked(!0)}},Tp=class extends yp{constructor(){super(),this.needsSwap=!1}render(e){e.state.buffers.stencil.setLocked(!1),e.state.buffers.stencil.setTest(!1)}},Ep=class{constructor(e,t){if(this.renderer=e,this._pixelRatio=e.getPixelRatio(),t===void 0){let n=e.getSize(new B);this._width=n.width,this._height=n.height,t=new $t(this._width*this._pixelRatio,this._height*this._pixelRatio,{type:v}),t.texture.name=`EffectComposer.rt1`}else this._width=t.width,this._height=t.height;this.renderTarget1=t,this.renderTarget2=t.clone(),this.renderTarget2.texture.name=`EffectComposer.rt2`,this.writeBuffer=this.renderTarget1,this.readBuffer=this.renderTarget2,this.renderToScreen=!0,this.passes=[],this.copyPass=new Cp(vp),this.copyPass.material.blending=0,this.timer=new $a}swapBuffers(){let e=this.readBuffer;this.readBuffer=this.writeBuffer,this.writeBuffer=e}addPass(e){this.passes.push(e),e.setSize(this._width*this._pixelRatio,this._height*this._pixelRatio)}insertPass(e,t){this.passes.splice(t,0,e),e.setSize(this._width*this._pixelRatio,this._height*this._pixelRatio)}removePass(e){let t=this.passes.indexOf(e);t!==-1&&this.passes.splice(t,1)}isLastEnabledPass(e){for(let t=e+1;t<this.passes.length;t++)if(this.passes[t].enabled)return!1;return!0}render(e){this.timer.update(),e===void 0&&(e=this.timer.getDelta());let t=this.renderer.getRenderTarget(),n=!1;for(let t=0,r=this.passes.length;t<r;t++){let r=this.passes[t];if(r.enabled!==!1){if(r.renderToScreen=this.renderToScreen&&this.isLastEnabledPass(t),r.render(this.renderer,this.writeBuffer,this.readBuffer,e,n),r.needsSwap){if(n){let t=this.renderer.getContext(),n=this.renderer.state.buffers.stencil;n.setFunc(t.NOTEQUAL,1,0xffffffff),this.copyPass.render(this.renderer,this.writeBuffer,this.readBuffer,e),n.setFunc(t.EQUAL,1,0xffffffff)}this.swapBuffers()}wp!==void 0&&(r instanceof wp?n=!0:r instanceof Tp&&(n=!1))}}this.renderer.setRenderTarget(t)}reset(e){if(e===void 0){let t=this.renderer.getSize(new B);this._pixelRatio=this.renderer.getPixelRatio(),this._width=t.width,this._height=t.height,e=this.renderTarget1.clone(),e.setSize(this._width*this._pixelRatio,this._height*this._pixelRatio)}this.renderTarget1.dispose(),this.renderTarget2.dispose(),this.renderTarget1=e,this.renderTarget2=e.clone(),this.writeBuffer=this.renderTarget1,this.readBuffer=this.renderTarget2}setSize(e,t){this._width=e,this._height=t;let n=this._width*this._pixelRatio,r=this._height*this._pixelRatio;this.renderTarget1.setSize(n,r),this.renderTarget2.setSize(n,r);for(let e=0;e<this.passes.length;e++)this.passes[e].setSize(n,r)}setPixelRatio(e){this._pixelRatio=e,this.setSize(this._width,this._height)}dispose(){this.renderTarget1.dispose(),this.renderTarget2.dispose(),this.copyPass.dispose()}},Dp={name:`OutputShader`,uniforms:{tDiffuse:{value:null},toneMappingExposure:{value:1}},vertexShader:`
		precision highp float;

		uniform mat4 modelViewMatrix;
		uniform mat4 projectionMatrix;

		attribute vec3 position;
		attribute vec2 uv;

		varying vec2 vUv;

		void main() {

			vUv = uv;
			gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

		}`,fragmentShader:`

		precision highp float;

		uniform sampler2D tDiffuse;

		#include <tonemapping_pars_fragment>
		#include <colorspace_pars_fragment>

		varying vec2 vUv;

		void main() {

			gl_FragColor = texture2D( tDiffuse, vUv );

			// tone mapping

			#ifdef LINEAR_TONE_MAPPING

				gl_FragColor.rgb = LinearToneMapping( gl_FragColor.rgb );

			#elif defined( REINHARD_TONE_MAPPING )

				gl_FragColor.rgb = ReinhardToneMapping( gl_FragColor.rgb );

			#elif defined( CINEON_TONE_MAPPING )

				gl_FragColor.rgb = CineonToneMapping( gl_FragColor.rgb );

			#elif defined( ACES_FILMIC_TONE_MAPPING )

				gl_FragColor.rgb = ACESFilmicToneMapping( gl_FragColor.rgb );

			#elif defined( AGX_TONE_MAPPING )

				gl_FragColor.rgb = AgXToneMapping( gl_FragColor.rgb );

			#elif defined( NEUTRAL_TONE_MAPPING )

				gl_FragColor.rgb = NeutralToneMapping( gl_FragColor.rgb );

			#elif defined( CUSTOM_TONE_MAPPING )

				gl_FragColor.rgb = CustomToneMapping( gl_FragColor.rgb );

			#endif

			// color space

			#ifdef SRGB_TRANSFER

				gl_FragColor = sRGBTransferOETF( gl_FragColor );

			#endif

		}`},Op=class extends yp{constructor(){super(),this.isOutputPass=!0,this.uniforms=pa.clone(Dp.uniforms),this.material=new _a({name:Dp.name,uniforms:this.uniforms,vertexShader:Dp.vertexShader,fragmentShader:Dp.fragmentShader}),this._fsQuad=new Sp(this.material),this._outputColorSpace=null,this._toneMapping=null}render(e,t,n){this.uniforms.tDiffuse.value=n.texture,this.uniforms.toneMappingExposure.value=e.toneMappingExposure,(this._outputColorSpace!==e.outputColorSpace||this._toneMapping!==e.toneMapping)&&(this._outputColorSpace=e.outputColorSpace,this._toneMapping=e.toneMapping,this.material.defines={},Bt.getTransfer(this._outputColorSpace)===`srgb`&&(this.material.defines.SRGB_TRANSFER=``),this._toneMapping===1?this.material.defines.LINEAR_TONE_MAPPING=``:this._toneMapping===2?this.material.defines.REINHARD_TONE_MAPPING=``:this._toneMapping===3?this.material.defines.CINEON_TONE_MAPPING=``:this._toneMapping===4?this.material.defines.ACES_FILMIC_TONE_MAPPING=``:this._toneMapping===6?this.material.defines.AGX_TONE_MAPPING=``:this._toneMapping===7?this.material.defines.NEUTRAL_TONE_MAPPING=``:this._toneMapping===5&&(this.material.defines.CUSTOM_TONE_MAPPING=``),this.material.needsUpdate=!0),this.renderToScreen===!0?(e.setRenderTarget(null),this._fsQuad.render(e)):(e.setRenderTarget(t),this.clear&&e.clear(e.autoClearColor,e.autoClearDepth,e.autoClearStencil),this._fsQuad.render(e))}dispose(){this.material.dispose(),this._fsQuad.dispose()}},kp=class extends yp{constructor(e,t,n=null,r=null,i=null){super(),this.scene=e,this.camera=t,this.overrideMaterial=n,this.clearColor=r,this.clearAlpha=i,this.clear=!0,this.clearDepth=!1,this.needsSwap=!1,this.isRenderPass=!0,this._oldClearColor=new U}render(e,t,n){let r=e.autoClear;e.autoClear=!1;let i,a;this.overrideMaterial!==null&&(a=this.scene.overrideMaterial,this.scene.overrideMaterial=this.overrideMaterial),this.clearColor!==null&&(e.getClearColor(this._oldClearColor),e.setClearColor(this.clearColor,e.getClearAlpha())),this.clearAlpha!==null&&(i=e.getClearAlpha(),e.setClearAlpha(this.clearAlpha)),this.clearDepth==1&&e.clearDepth(),e.setRenderTarget(this.renderToScreen?null:n),this.clear===!0&&e.clear(e.autoClearColor,e.autoClearDepth,e.autoClearStencil),e.render(this.scene,this.camera),this.clearColor!==null&&e.setClearColor(this._oldClearColor),this.clearAlpha!==null&&e.setClearAlpha(i),this.overrideMaterial!==null&&(this.scene.overrideMaterial=a),e.autoClear=r}},Ap={name:`LuminosityHighPassShader`,uniforms:{tDiffuse:{value:null},luminosityThreshold:{value:1},smoothWidth:{value:1},defaultColor:{value:new U(0)},defaultOpacity:{value:0}},vertexShader:`

		varying vec2 vUv;

		void main() {

			vUv = uv;

			gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

		}`,fragmentShader:`

		uniform sampler2D tDiffuse;
		uniform vec3 defaultColor;
		uniform float defaultOpacity;
		uniform float luminosityThreshold;
		uniform float smoothWidth;

		varying vec2 vUv;

		void main() {

			vec4 texel = texture2D( tDiffuse, vUv );

			float v = luminance( texel.xyz );

			vec4 outputColor = vec4( defaultColor.rgb, defaultOpacity );

			float alpha = smoothstep( luminosityThreshold, luminosityThreshold + smoothWidth, v );

			gl_FragColor = mix( outputColor, texel, alpha );

		}`},jp=class e extends yp{constructor(e,t=1,n,r){super(),this.strength=t,this.radius=n,this.threshold=r,this.resolution=e===void 0?new B(256,256):new B(e.x,e.y),this.clearColor=new U(0,0,0),this.needsSwap=!1,this.renderTargetsHorizontal=[],this.renderTargetsVertical=[],this.nMips=5;let i=Math.round(this.resolution.x/2),a=Math.round(this.resolution.y/2);this.renderTargetBright=new $t(i,a,{type:v,depthBuffer:!1}),this.renderTargetBright.texture.name=`UnrealBloomPass.bright`,this.renderTargetBright.texture.generateMipmaps=!1;for(let e=0;e<this.nMips;e++){let t=new $t(i,a,{type:v,depthBuffer:!1});t.texture.name=`UnrealBloomPass.h`+e,t.texture.generateMipmaps=!1,this.renderTargetsHorizontal.push(t);let n=new $t(i,a,{type:v,depthBuffer:!1});n.texture.name=`UnrealBloomPass.v`+e,n.texture.generateMipmaps=!1,this.renderTargetsVertical.push(n),i=Math.round(i/2),a=Math.round(a/2)}let o=Ap;this.highPassUniforms=pa.clone(o.uniforms),this.highPassUniforms.luminosityThreshold.value=r,this.highPassUniforms.smoothWidth.value=.01,this.materialHighPassFilter=new ga({uniforms:this.highPassUniforms,vertexShader:o.vertexShader,fragmentShader:o.fragmentShader}),this.separableBlurMaterials=[];let s=[6,10,14,18,22];i=Math.round(this.resolution.x/2),a=Math.round(this.resolution.y/2);for(let e=0;e<this.nMips;e++)this.separableBlurMaterials.push(this._getSeparableBlurMaterial(s[e])),this.separableBlurMaterials[e].uniforms.invSize.value=new B(1/i,1/a),i=Math.round(i/2),a=Math.round(a/2);this.compositeMaterial=this._getCompositeMaterial(this.nMips),this.compositeMaterial.uniforms.blurTexture1.value=this.renderTargetsVertical[0].texture,this.compositeMaterial.uniforms.blurTexture2.value=this.renderTargetsVertical[1].texture,this.compositeMaterial.uniforms.blurTexture3.value=this.renderTargetsVertical[2].texture,this.compositeMaterial.uniforms.blurTexture4.value=this.renderTargetsVertical[3].texture,this.compositeMaterial.uniforms.blurTexture5.value=this.renderTargetsVertical[4].texture,this.compositeMaterial.uniforms.bloomStrength.value=t,this.compositeMaterial.uniforms.bloomRadius.value=.1;let c=[1,.8,.6,.4,.2];this.compositeMaterial.uniforms.bloomFactors.value=c,this.bloomTintColors=[new V(1,1,1),new V(1,1,1),new V(1,1,1),new V(1,1,1),new V(1,1,1)],this.compositeMaterial.uniforms.bloomTintColors.value=this.bloomTintColors,this.copyUniforms=pa.clone(vp.uniforms),this.blendMaterial=new ga({uniforms:this.copyUniforms,vertexShader:vp.vertexShader,fragmentShader:vp.fragmentShader,premultipliedAlpha:!0,blending:2,depthTest:!1,depthWrite:!1,transparent:!0}),this._oldClearColor=new U,this._oldClearAlpha=1,this._basic=new di,this._fsQuad=new Sp(null)}dispose(){for(let e=0;e<this.renderTargetsHorizontal.length;e++)this.renderTargetsHorizontal[e].dispose();for(let e=0;e<this.renderTargetsVertical.length;e++)this.renderTargetsVertical[e].dispose();this.renderTargetBright.dispose();for(let e=0;e<this.separableBlurMaterials.length;e++)this.separableBlurMaterials[e].dispose();this.compositeMaterial.dispose(),this.blendMaterial.dispose(),this._basic.dispose(),this._fsQuad.dispose()}setSize(e,t){let n=Math.round(e/2),r=Math.round(t/2);this.renderTargetBright.setSize(n,r);for(let e=0;e<this.nMips;e++)this.renderTargetsHorizontal[e].setSize(n,r),this.renderTargetsVertical[e].setSize(n,r),this.separableBlurMaterials[e].uniforms.invSize.value=new B(1/n,1/r),n=Math.round(n/2),r=Math.round(r/2)}render(t,n,r,i,a){t.getClearColor(this._oldClearColor),this._oldClearAlpha=t.getClearAlpha();let o=t.autoClear;t.autoClear=!1,t.setClearColor(this.clearColor,0),a&&t.state.buffers.stencil.setTest(!1),this.renderToScreen&&(this._fsQuad.material=this._basic,this._basic.map=r.texture,t.setRenderTarget(null),t.clear(),this._fsQuad.render(t)),this.highPassUniforms.tDiffuse.value=r.texture,this.highPassUniforms.luminosityThreshold.value=this.threshold,this._fsQuad.material=this.materialHighPassFilter,t.setRenderTarget(this.renderTargetBright),t.clear(),this._fsQuad.render(t);let s=this.renderTargetBright;for(let n=0;n<this.nMips;n++)this._fsQuad.material=this.separableBlurMaterials[n],this.separableBlurMaterials[n].uniforms.colorTexture.value=s.texture,this.separableBlurMaterials[n].uniforms.direction.value=e.BlurDirectionX,t.setRenderTarget(this.renderTargetsHorizontal[n]),t.clear(),this._fsQuad.render(t),this.separableBlurMaterials[n].uniforms.colorTexture.value=this.renderTargetsHorizontal[n].texture,this.separableBlurMaterials[n].uniforms.direction.value=e.BlurDirectionY,t.setRenderTarget(this.renderTargetsVertical[n]),t.clear(),this._fsQuad.render(t),s=this.renderTargetsVertical[n];this._fsQuad.material=this.compositeMaterial,this.compositeMaterial.uniforms.bloomStrength.value=this.strength,this.compositeMaterial.uniforms.bloomRadius.value=this.radius,this.compositeMaterial.uniforms.bloomTintColors.value=this.bloomTintColors,t.setRenderTarget(this.renderTargetsHorizontal[0]),t.clear(),this._fsQuad.render(t),this._fsQuad.material=this.blendMaterial,this.copyUniforms.tDiffuse.value=this.renderTargetsHorizontal[0].texture,a&&t.state.buffers.stencil.setTest(!0),this.renderToScreen?(t.setRenderTarget(null),this._fsQuad.render(t)):(t.setRenderTarget(r),this._fsQuad.render(t)),t.setClearColor(this._oldClearColor,this._oldClearAlpha),t.autoClear=o}_getSeparableBlurMaterial(e){let t=[],n=e/3;for(let r=0;r<e;r++)t.push(.39894*Math.exp(-.5*r*r/(n*n))/n);let r=[],i=[];for(let n=1;n<e;n+=2){let a=t[n],o=n+1<e?t[n+1]:0,s=a+o;r.push((n*a+(n+1)*o)/s),i.push(s)}return new ga({defines:{KERNEL_PAIRS:r.length},uniforms:{colorTexture:{value:null},invSize:{value:new B(.5,.5)},direction:{value:new B(.5,.5)},centerWeight:{value:t[0]},gaussianOffsets:{value:r},gaussianWeights:{value:i}},vertexShader:`

				varying vec2 vUv;

				void main() {

					vUv = uv;
					gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

				}`,fragmentShader:`

				#include <common>

				varying vec2 vUv;

				uniform sampler2D colorTexture;
				uniform vec2 invSize;
				uniform vec2 direction;
				uniform float centerWeight;
				uniform float gaussianOffsets[KERNEL_PAIRS];
				uniform float gaussianWeights[KERNEL_PAIRS];

				void main() {

					vec3 diffuseSum = texture2D( colorTexture, vUv ).rgb * centerWeight;

					for ( int i = 0; i < KERNEL_PAIRS; i ++ ) {

						vec2 uvOffset = direction * invSize * gaussianOffsets[ i ];
						vec3 sample1 = texture2D( colorTexture, vUv + uvOffset ).rgb;
						vec3 sample2 = texture2D( colorTexture, vUv - uvOffset ).rgb;
						diffuseSum += ( sample1 + sample2 ) * gaussianWeights[ i ];

					}

					gl_FragColor = vec4( diffuseSum, 1.0 );

				}`})}_getCompositeMaterial(e){return new ga({defines:{NUM_MIPS:e},uniforms:{blurTexture1:{value:null},blurTexture2:{value:null},blurTexture3:{value:null},blurTexture4:{value:null},blurTexture5:{value:null},bloomStrength:{value:1},bloomFactors:{value:null},bloomTintColors:{value:null},bloomRadius:{value:0}},vertexShader:`

				varying vec2 vUv;

				void main() {

					vUv = uv;
					gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );

				}`,fragmentShader:`

				varying vec2 vUv;

				uniform sampler2D blurTexture1;
				uniform sampler2D blurTexture2;
				uniform sampler2D blurTexture3;
				uniform sampler2D blurTexture4;
				uniform sampler2D blurTexture5;
				uniform float bloomStrength;
				uniform float bloomRadius;
				uniform float bloomFactors[NUM_MIPS];
				uniform vec3 bloomTintColors[NUM_MIPS];

				float lerpBloomFactor( const in float factor ) {

					float mirrorFactor = 1.2 - factor;
					return mix( factor, mirrorFactor, bloomRadius );

				}

				void main() {

					// 3.0 for backwards compatibility with previous alpha-based intensity
					vec3 bloom = 3.0 * bloomStrength * (
						lerpBloomFactor( bloomFactors[ 0 ] ) * bloomTintColors[ 0 ] * texture2D( blurTexture1, vUv ).rgb +
						lerpBloomFactor( bloomFactors[ 1 ] ) * bloomTintColors[ 1 ] * texture2D( blurTexture2, vUv ).rgb +
						lerpBloomFactor( bloomFactors[ 2 ] ) * bloomTintColors[ 2 ] * texture2D( blurTexture3, vUv ).rgb +
						lerpBloomFactor( bloomFactors[ 3 ] ) * bloomTintColors[ 3 ] * texture2D( blurTexture4, vUv ).rgb +
						lerpBloomFactor( bloomFactors[ 4 ] ) * bloomTintColors[ 4 ] * texture2D( blurTexture5, vUv ).rgb
					);

					float bloomAlpha = max( bloom.r, max( bloom.g, bloom.b ) );
					gl_FragColor = vec4( bloom, bloomAlpha );

				}`})}};jp.BlurDirectionX=new B(1,0),jp.BlurDirectionY=new B(0,1);var Mp=class extends An{constructor(e=document.createElement(`div`)){super(),this.isCSS2DObject=!0,this.element=e,this.element.style.position=`absolute`,this.element.style.userSelect=`none`,this.element.setAttribute(`draggable`,!1),this.center=new B(.5,.5),this.rotation2D=0,this.addEventListener(`removed`,function(){this.traverse(function(e){e.element&&e.element instanceof e.element.ownerDocument.defaultView.Element&&e.element.parentNode!==null&&e.element.remove()})})}copy(e,t){return super.copy(e,t),this.element=e.element.cloneNode(!0),this.center=e.center,this.rotation2D=e.rotation2D,this}},Np=new V,Pp=new nn,Fp=new nn,Ip=new V,Lp=new V,Rp=class{constructor(e={}){let t=this,n,r,i,a,o={objects:new WeakMap},s=e.element===void 0?document.createElement(`div`):e.element;s.style.overflow=`hidden`,this.domElement=s,this.sortObjects=!0,this.getSize=function(){return{width:n,height:r}},this.render=function(e,t){e.matrixWorldAutoUpdate===!0&&e.updateMatrixWorld(),t.parent===null&&t.matrixWorldAutoUpdate===!0&&t.updateMatrixWorld(),Pp.copy(t.matrixWorldInverse),Fp.multiplyMatrices(t.projectionMatrix,Pp),l(e,e,t),this.sortObjects&&f(e)},this.setSize=function(e,t){n=e,r=t,i=n/2,a=r/2,s.style.width=e+`px`,s.style.height=t+`px`};function c(e){e.isCSS2DObject&&(e.element.style.display=`none`);for(let t=0,n=e.children.length;t<n;t++)c(e.children[t])}function l(e,n,r){if(e.visible===!1)c(e);else{if(e.isCSS2DObject){Np.setFromMatrixPosition(e.matrixWorld),Np.applyMatrix4(Fp);let c=Np.z>=-1&&Np.z<=1&&e.layers.test(r.layers)===!0,l=e.element;if(l.style.display=c===!0?``:`none`,c===!0){e.onBeforeRender(t,n,r);let o=100*e.center.x,c=100*e.center.y;l.style.transformOrigin=`${o}% ${c}%`;let u=-e.rotation2D,d=Np.x*i+i,f=-Np.y*a+a;l.style.transform=`translate(${-o}%, ${-c}%) translate(${d}px, ${f}px) rotate(${u}rad)`,l.parentNode!==s&&s.appendChild(l),e.onAfterRender(t,n,r)}let d={distanceToCameraSquared:u(r,e)};o.objects.set(e,d)}for(let t=0,i=e.children.length;t<i;t++)l(e.children[t],n,r)}}function u(e,t){return Ip.setFromMatrixPosition(e.matrixWorld),Lp.setFromMatrixPosition(t.matrixWorld),Ip.distanceToSquared(Lp)}function d(e){let t=[];return e.traverseVisible(function(e){e.isCSS2DObject&&t.push(e)}),t}function f(e){let t=d(e).sort(function(e,t){return e.renderOrder===t.renderOrder?o.objects.get(e).distanceToCameraSquared-o.objects.get(t).distanceToCameraSquared:t.renderOrder-e.renderOrder}),n=t.length;for(let e=0,r=t.length;e<r;e++)t[e].element.style.zIndex=n-e}}},zp=.12;function Bp(e,t=8e3,n=24){if(!e.anzahl||!e.breite||!e.hoehe)return{sterne:0,ringe:0};let r=n,i=Math.max(1,Math.round(n*e.hoehe/e.breite)),a=new Float32Array(r*i),o=new Float32Array(r*i),s=Math.max(1,Math.floor(e.anzahl/t)),c=e.kamera.matrixWorldInverse.elements,l=e.kamera.projectionMatrix.elements,u=0,d=new V;for(let t=0;t<e.anzahl;t+=s){if(u++,e.sicht[t]<=0)continue;e.ort?e.ort(t,d):d.set(e.pos[t*3],e.pos[t*3+1],e.pos[t*3+2]);let n=d.x,s=d.y,f=d.z,p=c[0]*n+c[4]*s+c[8]*f+c[12],m=c[1]*n+c[5]*s+c[9]*f+c[13],h=-(c[2]*n+c[6]*s+c[10]*f+c[14]);if(h<=0)continue;let g=l[0]*p/h,_=l[5]*m/h;if(g<-1||g>1||_<-1||_>1)continue;let v=Math.max(e.hell[t]*e.uGroesse*Math.min(Math.max(e.uRef/h,zp),3),1.1),y=Math.min(r-1,Math.floor((g+1)/2*r)),b=Math.min(i-1,Math.floor((_+1)/2*i));a[b*r+y]+=v*v,e.marker[t]>=0&&(o[b*r+y]+=50)}if(!u)return{sterne:0,ringe:0};let f=e.anzahl/u/(e.breite*e.hoehe/(r*i)),p=e=>Up(Array.from(e).filter(e=>e>0).map(e=>e*f).sort((e,t)=>e-t),.97);return{sterne:p(a),ringe:p(o)}}function Vp(e){if(e<=.3)return{pixel:15,deckkraft:.9};let t=.3/e;return{pixel:Math.max(9,15*Math.sqrt(t)),deckkraft:Math.max(Hp,.9*t)}}var Hp=.55;function Up(e,t){return e.length?e[Math.min(e.length-1,Math.floor(e.length*t))]:0}var Wp=.3,Gp={knie:.4,grenze:.92,weite:3};function Kp(e,t=.5,n=Wp){return e<=t?1:Math.max(qp(e,n),t/e)}function qp(e,t=Wp){return e<=2?t:Math.max(.06,t*Math.sqrt(2/e))}function Jp(e,t=.6){return e<=1?t:Math.max(.15,t/Math.sqrt(e))}function Yp(e,t){return Math.min(1,e*t)}function Xp(e){return 2.6-1.5*Math.min(1,Math.max(0,(e-.03)/.47))}function Zp(e,t,n,r,i=12e3){if(!e.anzahl||!e.breite||!e.hoehe)return 0;let a=Math.max(1,Math.floor(e.anzahl/i)),o=e.kamera.matrixWorldInverse.elements,s=e.kamera.projectionMatrix.elements,c=new V,l=0,u=0;for(let i=0;i<e.anzahl;i+=a){if(l++,e.sicht[i]<.5)continue;e.ort?e.ort(i,c):c.set(e.pos[i*3],e.pos[i*3+1],e.pos[i*3+2]);let{x:a,y:d,z:f}=c,p=-(o[2]*a+o[6]*d+o[10]*f+o[14]);if(p<=0)continue;let m=s[0]*(o[0]*a+o[4]*d+o[8]*f+o[12])/p,h=s[5]*(o[1]*a+o[5]*d+o[9]*f+o[13])/p;Math.hypot((m+1)/2*e.breite-t,(1-h)/2*e.hoehe-n)<=r&&u++}return u*(e.anzahl/l)}function Qp(e){return e<=120?1:120/e}function $p(e,t,n,r=.35){let i=1-Math.exp(-n/r);return e+(t-e)*i}var em=250,tm=class{u;bloom;ziel={hell:1,minPx:1.1,ring:{pixel:15,deckkraft:.9},bloom:.6};korrektur=1;leuchten=.6;bedeckung=0;zuletzt=0;sofort=!0;constructor(e,t){this.u=e,this.bloom=t}neuSchaetzen(e=!1){this.zuletzt=0,this.sofort||=e}setzeLeuchten(e){this.leuchten=e,this.ziel.bloom=Jp(this.bedeckung,e)}setzeHelligkeit(e){this.korrektur=2**e,this.neuSchaetzen(!0)}regle(e,t,n){let{u:r,ziel:i}=this;if(e-this.zuletzt>em){let t=n();if(t.anzahl){this.zuletzt=e;let n=Bp(t);this.bedeckung=n.sterne,i.hell=Yp(Kp(n.sterne),this.korrektur),i.ring=Vp(n.ringe),i.minPx=Xp(n.sterne),i.bloom=Jp(n.sterne,this.leuchten),this.sofort&&=(r.uHell.value=i.hell,r.uMinPx.value=i.minPx,this.bloom.strength=i.bloom,r.uRingPx.value=i.ring.pixel,r.uRingDeckkraft.value=i.ring.deckkraft,!1)}}r.uHell.value=$p(r.uHell.value,i.hell,t),r.uMinPx.value=$p(r.uMinPx.value,i.minPx,t),r.uRingPx.value=$p(r.uRingPx.value,i.ring.pixel,t),r.uRingDeckkraft.value=$p(r.uRingDeckkraft.value,i.ring.deckkraft,t),this.bloom.strength=$p(this.bloom.strength,i.bloom,t)}};function nm(e,t,n,r,i,a,o){if(o){let r=i-n.winkel,o=Math.cos(r),s=Math.sin(r),c=e=>{let t=e.x-a.x,n=e.y-a.y;e.set(a.x+o*t-s*n,a.y+s*t+o*n,e.z)};c(e),c(t),c(n.pos)}let s=r.clone().sub(n.pos);e.add(s),t.add(s)}function rm(e,t){return Math.atan2(e.y-t.y,e.x-t.x)}function im(e,t,n){e.updateMatrixWorld();let r=new nn().multiplyMatrices(e.projectionMatrix,e.matrixWorldInverse).elements;return(e,i,a,o)=>{let s=r[3]*e+r[7]*i+r[11]*a+r[15];return s<=0?!1:(o[0]=((r[0]*e+r[4]*i+r[8]*a+r[12])/s+1)*t/2,o[1]=(1-(r[1]*e+r[5]*i+r[9]*a+r[13])/s)*n/2,o[2]=s,!0)}}function am(e){e.traverse(e=>{if(e instanceof Mp&&e.element.remove(),e instanceof Ci||e instanceof Vi||e instanceof Zi||e instanceof ii){e instanceof ii||e.geometry.dispose();for(let t of[e.material].flat())t.map?.dispose(),t.dispose()}})}function om(e,t,n=!1){let r=document.createElement(`canvas`);r.width=r.height=128;let i=r.getContext(`2d`);if(n){i.strokeStyle=e,i.lineWidth=5,i.shadowColor=e,i.shadowBlur=12,i.beginPath(),i.arc(64,64,46,0,Math.PI*2),i.stroke();for(let e=0;e<4;e++){let t=e*Math.PI/2;i.beginPath(),i.moveTo(64+Math.cos(t)*52,64+Math.sin(t)*52),i.lineTo(64+Math.cos(t)*62,64+Math.sin(t)*62),i.stroke()}}else{let n=i.createRadialGradient(64,64,0,64,64,64);n.addColorStop(0,e),n.addColorStop(.25,e),n.addColorStop(1,t),i.fillStyle=n,i.fillRect(0,0,128,128)}let a=new ea(r);return a.colorSpace=Ve,a}function sm(e,t){let n=document.createElement(`div`);return n.className=t,n.textContent=e,new Mp(n)}function cm(e){return e<.5?4*e*e*e:1-(-2*e+2)**3/2}function lm(e){let t=e/5,n=10**Math.floor(Math.log10(t));for(let e of[1,2,2.5,5,10])if(e*n>=t)return e*n;return 10*n}function um(e){return e>=1e3?`${(e/1e3).toLocaleString(du(),{maximumFractionDigits:1})} kpc`:`${e.toLocaleString(du())} pc`}var dm=class{kamera;steuerung;orte;flug=null;folge=-1;anker=`mitfliegen`;ankerAlt=null;onAngekommen=()=>{};constructor(e,t,n){this.kamera=e,this.steuerung=t,this.orte=n}get abstand(){return this.kamera.position.distanceTo(this.steuerung.target)}setzeAnker(e){this.anker=e}fliege(e,t,n,r=-1){this.flug={von:this.kamera.position.clone(),nach:e,zielVon:this.steuerung.target.clone(),zielNach:t,t0:performance.now(),dauer:n,folgen:r},this.folge=-1}fliegeZuPunkt(e,t,n=-1){let r=this.kamera.position.clone().sub(this.steuerung.target).normalize();this.fliege(e.clone().add(r.multiplyScalar(t)),e.clone(),1500,n)}brichFlugAb(){this.flug=null}merkeFolge(e){let t=e&&this.folge>=0?this.orte.nummer(this.folge):null;return()=>{this.folge=t===null?-1:this.orte.indexVon(t),this.flug&&(this.flug.folgen=-1)}}bewege(e,t){this.flug?this.setzeFlugFort(this.flug,e):this.folgeAnker(t),this.steuerung.update()}setzeFlugFort(e,t){let n=Math.min(1,(t-e.t0)/e.dauer),r=cm(n),i=e.folgen>=0?this.orte.positionVon(e.folgen):e.zielNach,a=e.nach.clone().sub(e.zielNach);this.steuerung.target.lerpVectors(e.zielVon,i,r),this.kamera.position.lerpVectors(e.von,i.clone().add(a),r),n>=1&&(this.folge=e.folgen,this.flug=null,this.onAngekommen())}folgeAnker(e){if(this.anker===`fest`||this.folge<0&&!e){this.ankerAlt=null;return}let t=this.folge>=0?this.orte.positionVon(this.folge):this.orte.sonnePosition(),n=this.folge>=0?`stern:${this.orte.nummer(this.folge)}`:`sonne`,r=this.orte.zentrum,i=rm(t,r);this.ankerAlt?.schluessel===n&&nm(this.steuerung.target,this.kamera.position,this.ankerAlt,t,i,r,this.anker===`mitdrehen`&&this.orte.kosmisch),this.ankerAlt={schluessel:n,pos:t,winkel:i}}},fm=2048,pm=8,mm=e=>{let t=e.toPrecision(12);return/[.e]/.test(t)?t:`${t}.0`},hm=`
  precision highp float;
  precision highp sampler2D;
  uniform sampler2D uOrt, uTempo, uFeld;
  uniform float uH;                 // Schrittweite (Myr), negativ = rückwärts
  uniform int uSchritte;
  uniform vec2 uSkala, uGitter;     // Krümmung der Achsen (pc), Zahl der Gitterpunkte (R, |z|)
  uniform float uMaxPc;
  vec4 gewichte(float t) {
    return vec4(-t * (t - 1.0) * (t - 2.0) / 6.0, (t + 1.0) * (t - 1.0) * (t - 2.0) / 2.0,
                -(t + 1.0) * t * (t - 2.0) / 2.0, (t + 1.0) * t * (t - 1.0) / 6.0);
  }
  vec2 tabelle(ivec2 p) {           // jenseits von 0 gespiegelt: a_R wechselt mit R das Vorzeichen, a_z mit z
    vec2 f = texelFetch(uFeld, min(abs(p), ivec2(uGitter) - 1), 0).rg;
    return vec2(p.x < 0 ? -f.x : f.x, p.y < 0 ? -f.y : f.y);
  }
  vec3 beschleunigung(vec3 q) {     // wie beschleunigung() in bahnfeld.ts
    float r = length(q), m = r > uMaxPc ? uMaxPc / r : 1.0, quer = length(q.xy);
    vec2 g = min(asinh(vec2(quer, abs(q.z)) * m / uSkala) / asinh(uMaxPc / uSkala) * (uGitter - 1.0), uGitter - 1.001);
    ivec2 i = ivec2(g);
    vec4 a = gewichte(g.x - float(i.x)), b = gewichte(g.y - float(i.y));
    vec2 f = vec2(0.0);
    for (int k = 0; k < 4; k++) {
      ivec2 p = i + ivec2(-1, k - 1);
      f += b[k] * (a.x * tabelle(p) + a.y * tabelle(p + ivec2(1, 0)) + a.z * tabelle(p + ivec2(2, 0)) + a.w * tabelle(p + ivec2(3, 0)));
    }
    f *= m * m;
    return vec3(q.xy * (f.x / max(quer, 1e-6)), f.y * sign(q.z));
  }
  void schritt(inout vec3 q, inout vec3 w, float h) {
    float aussen = ${mm((1-2*fd)/2)} * h, innen = ${mm(fd)} * h;
    q += ${mm(dd)} * h * w;                      w += aussen * beschleunigung(q);
    q += ${mm(pd)} * h * w;                     w += innen * beschleunigung(q);
    q += ${mm(1-2*(pd+dd))} * h * w;      w += innen * beschleunigung(q);
    q += ${mm(pd)} * h * w;                     w += aussen * beschleunigung(q);
    q += ${mm(dd)} * h * w;
  }`,gm=`void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }`,_m=class{renderer;kraft;sonne;feld;paare=[];anzeige=null;aktiv=0;k=0;zeit=0;angezeigt=NaN;budget=32;quad;weiter;zeige;start=null;anzahl=0;einer=new Float32Array(4);static moeglich(e){return e.extensions.has(`EXT_color_buffer_float`)}constructor(e,t,n){this.renderer=e,this.kraft=t,this.sonne=n,this.feld=new Ei(t.werte,t.nr,t.nz,ee,_),this.feld.needsUpdate=!0;let r=()=>({uOrt:{value:null},uTempo:{value:null},uFeld:{value:this.feld},uH:{value:0},uSchritte:{value:1},uSkala:{value:new B(t.skalaR,t.skalaZ)},uGitter:{value:new B(t.nr,t.nz)},uMaxPc:{value:t.maxPc}}),i={vertexShader:gm,glslVersion:qe,depthTest:!1,depthWrite:!1,blending:0};this.weiter=new ga({...i,uniforms:r(),fragmentShader:`${hm}
  layout(location = 0) out vec4 aOrt;
  layout(location = 1) out vec4 aTempo;
  void main() {
    ivec2 p = ivec2(gl_FragCoord.xy);
    vec3 q = texelFetch(uOrt, p, 0).xyz, w = texelFetch(uTempo, p, 0).xyz;
    for (int n = 0; n < uSchritte; n++) schritt(q, w, uH);
    aOrt = vec4(q, 1.0); aTempo = vec4(w, 1.0);
  }`});let a=hd(t,n);this.zeige=new ga({...i,uniforms:{...r(),uRahmen:{value:new V(a.abstand,a.cos,a.sin)}},fragmentShader:`${hm}
  uniform vec3 uRahmen;
  layout(location = 0) out vec4 aOrt;
  void main() {
    ivec2 p = ivec2(gl_FragCoord.xy);
    vec3 q = texelFetch(uOrt, p, 0).xyz, w = texelFetch(uTempo, p, 0).xyz;
    if (uH != 0.0) schritt(q, w, uH);
    aOrt = vec4(uRahmen.x - (uRahmen.y * q.x + uRahmen.z * q.z), q.y, -uRahmen.z * q.x + uRahmen.y * q.z, 1.0);   // wie kartenOrt()
  }`}),this.quad=new Sp(this.weiter)}lade(e,t){this.anzahl=e.length/3;let n=fm,r=Math.max(1,Math.ceil(this.anzahl/n));if(r>this.renderer.capabilities.maxTextureSize)throw Error(`Zu viele Sterne für die Grafikkarte.`);let i=new Float32Array(n*r*4),o=new Float32Array(n*r*4),s=hd(this.kraft,this.sonne);for(let n=0,r=0,a=0;n<this.anzahl;n++,r+=3,a+=4)gd(s,e[r],e[r+1],e[r+2],t[r],t[r+1],t[r+2],i,a,o,a);this.entsorgeSterne();let c=e=>{let t=new Ei(e,n,r,E,_);return t.needsUpdate=!0,t},l={type:_,format:E,minFilter:a,magFilter:a,depthBuffer:!1};this.start={ort:c(i),tempo:c(o)},this.paare=[0,1].map(()=>new $t(n,r,{...l,count:2})),this.anzeige=new $t(n,r,l),this.zurueckAufHeute()}zurueckAufHeute(){this.k=0,this.angezeigt=NaN,this.male(this.weiter,this.paare[this.aktiv],this.start.ort,this.start.tempo,0,0)}male(e,t,n,r,i,a){let o=this.renderer.getRenderTarget();e.uniforms.uOrt.value=n,e.uniforms.uTempo.value=r,e.uniforms.uH.value=i,e.uniforms.uSchritte.value=a,this.quad.material=e,this.renderer.setRenderTarget(t),this.quad.render(this.renderer),this.renderer.setRenderTarget(o)}setzeZeit(e){this.zeit=e}rechne(e){if(!this.start||!this.anzeige||this.angezeigt===this.zeit)return!0;let t=Math.trunc(this.zeit/ud);Math.abs(t)<Math.abs(t-this.k)&&this.zurueckAufHeute(),t!==this.k&&(this.budget=Math.min(1024,Math.max(8,Math.round(this.budget*(e<.02?1.5:e>.04?.6:1)))));let n=this.budget;for(;t!==this.k&&n>0;){let e=Math.min(pm,Math.abs(t-this.k),n),r=Math.sign(t-this.k),[i,a]=this.paare[this.aktiv].textures;this.aktiv=1-this.aktiv,this.male(this.weiter,this.paare[this.aktiv],i,a,r*ud,e),this.k+=r*e,n-=e}let r=t===this.k,i=r?this.zeit-t*ud:0,[a,o]=this.paare[this.aktiv].textures;return this.male(this.zeige,this.anzeige,a,o,i,1),this.angezeigt=r?this.zeit:this.k*ud,r}get sichtbareZeit(){return this.angezeigt||0}get ortTextur(){return this.anzeige?.texture??null}liesOrte(){let e=this.anzeige,t=new Float32Array(e.width*e.height*4);return this.renderer.readRenderTargetPixels(e,0,0,e.width,e.height,t),t}liesOrt(e){return this.renderer.readRenderTargetPixels(this.anzeige,e%fm,Math.floor(e/fm),1,1,this.einer),{x:this.einer[0],y:this.einer[1],z:this.einer[2]}}async liesOrteNebenbei(){let e=this.anzeige,t=new Float32Array(e.width*e.height*4);return await this.renderer.readRenderTargetPixelsAsync(e,0,0,e.width,e.height,t),t}entsorgeSterne(){this.paare.forEach(e=>e.dispose()),this.anzeige?.dispose(),this.start?.ort.dispose(),this.start?.tempo.dispose(),this.paare=[],this.anzeige=null,this.start=null,this.aktiv=0}entsorge(){this.entsorgeSterne(),this.feld.dispose(),this.weiter.dispose(),this.zeige.dispose(),this.quad.dispose()}},vm=cd*1e-6,ym={sternhaufen:0,kugelsternhaufen:1,maser:2,pulsar:3,planetensystem:4},bm=`
  uniform float uZeit;        // Jahre relativ zur Gaia-Epoche 2017,5
  uniform float uRingPx;      // Mindestgröße markierter Sterne (Ring), siehe belichtung.ringDarstellung
  uniform float uPixelRatio;
  uniform float uMinPx;       // Mindestgröße eines Sterns (siehe belichtung.mindestGroesse)
  uniform float uFokusPx;     // Radius des Fokus unter der Maus in Gerätepixeln (0 = aus)
  uniform vec2 uMaus;         // Mausposition in Gerätepixeln (Ursprung unten links)
  uniform vec2 uAufloesung;   // Bildgröße in Gerätepixeln
  uniform float uFokusAnteil; // in dichten Feldern nur ein Teil der Sterne (sonst weißer Fleck)
  varying float vFokus;
  uniform float uGroesse;     // Regler "Sterngröße"
  uniform float uRef;         // Bezugsabstand (wächst mit dem Kamera-Abstand)
  uniform float uModus;       // 0 = "nah" (geradlinig, Ruhesystem der Sonne), 1 = "kosmisch" (Orte aus uOrte)
  uniform highp sampler2D uOrte;  // Ort jedes Sterns zur gezeigten Zeit, berechnet in bahngpu.ts
  attribute vec3 aVel;        // km/s
  attribute vec3 aFarbe;
  attribute float aHell;      // Grundgröße aus der absoluten Helligkeit
  attribute float aMarker;    // -1 = kein Ring, sonst Index der Ringfarbe
  attribute float aSicht;     // 0 = versteckt, 0.1 = abgedunkelt, 1 = normal
  varying vec3 vFarbe;
  varying float vMarker;
  varying float vKern;
  varying float vSicht;
  void main() {
    vec3 p;
    float sicht = aSicht;
    if (uModus > 0.5) {
      p = texelFetch(uOrte, ivec2(gl_VertexID % ${fm}, gl_VertexID / ${fm}), 0).xyz;
    } else {
      p = position + aVel * (uZeit * ${vm.toExponential()});
    }
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    gl_Position = projectionMatrix * mv;
    float abstand = max(-mv.z, 1e-6);
    float kern = max(aHell * uGroesse * clamp(uRef / abstand, ${zp.toFixed(2)}, ${3 .toFixed(2)}), uMinPx);
    float gesamt = kern * 2.4;
    if (aMarker >= 0.0) gesamt = max(gesamt, uRingPx);
    // Fokus: Sterne rund um den Mauszeiger werden größer und bekommen einen feinen Ring
    vFokus = 0.0;
    bool ausgewaehlt = fract(float(gl_VertexID) * 0.6180339887) <= uFokusAnteil;    // feste Auswahl, flimmert nicht
    if (uFokusPx > 0.0 && gl_Position.w > 0.0 && sicht >= 0.5 && ausgewaehlt) {
      vec2 schirm = (gl_Position.xy / gl_Position.w * 0.5 + 0.5) * uAufloesung;
      vFokus = 1.0 - smoothstep(0.55 * uFokusPx, uFokusPx, distance(schirm, uMaus));
      kern = mix(kern, max(kern, 3.2), vFokus);
      gesamt = mix(gesamt, max(gesamt, 12.0), vFokus);
    }
    vKern = kern / gesamt;
    vFarbe = aFarbe; vMarker = aMarker; vSicht = sicht;
    gl_PointSize = gesamt * uPixelRatio;
    if (sicht <= 0.001) { gl_PointSize = 0.0; gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }
  }`,xm=bm.replace(`void main() {`,`varying float vPickId;
  void main() {`).replace(`if (sicht <= 0.001) {`,`vPickId = float(gl_VertexID) + 1.0;
    gl_PointSize = max(kern, aMarker >= 0.0 ? 8.0 : 4.0) * uPixelRatio;
    if (sicht < 0.5) {`),Sm=`
  uniform float uHell;        // Helligkeit der Sterne (Belichtungsautomatik, siehe belichtung.ts)
  varying float vFokus;
  varying vec3 vFarbe;
  varying float vMarker;
  varying float vKern;
  varying float vSicht;
  void main() {
    float r = length(gl_PointCoord - 0.5) * 2.0;      // 0 = Mitte, 1 = Rand
    if (r > 1.0) discard;
    float rk = r / vKern;
    float kern = exp(-rk * rk * 2.0);                  // heller Kern
    float glow = exp(-r * r * 10.0) * 0.10;            // kleiner Schein (sonst Nebel bei vielen Sternen)
    vec3 farbe = (vFarbe * (kern * 1.1 + glow) + vec3(pow(kern, 4.0) * 0.3)) * uHell;
    float alpha = clamp(kern * 0.85 + glow, 0.0, 1.0) * uHell;
    if (vFokus > 0.0) {
      float kreis = smoothstep(0.13, 0.0, abs(r - 0.78));
      farbe += (vFarbe * kern * 0.45 + vec3(0.45, 0.75, 0.85) * kreis * 0.45) * vFokus;
      alpha = max(alpha, (kern * 0.8 + kreis * 0.6) * vFokus);
    }
    gl_FragColor = vec4(farbe * vSicht, alpha * vSicht);
  }`,Cm=`
  uniform vec3 uMarkerFarben[${Yl.length}];
  uniform float uRingDeckkraft;
  varying float vMarker;
  varying float vSicht;
  void main() {
    if (vMarker < 0.0) discard;
    float r = length(gl_PointCoord - 0.5) * 2.0;
    float ring = smoothstep(0.10, 0.0, abs(r - 0.80));
    // dunkler Saum innen und außen: hebt den farbigen Ring auch vor dichtem, hellem Sternfeld ab
    float saum = smoothstep(0.22, 0.10, abs(r - 0.80)) * (1.0 - ring);
    if (ring + saum < 0.02) discard;
    vec3 farbe = uMarkerFarben[int(vMarker + 0.5)] * ring / max(ring + saum * 0.6, 1e-3);
    gl_FragColor = vec4(farbe, (ring + saum * 0.6) * uRingDeckkraft * vSicht);
  }`,wm=`
  uniform float uPixelRatio;
  uniform float uRef;         // wie bei den Sternen: Symbole schrumpfen mit der Entfernung
  attribute vec3 aFarbe;
  attribute float aForm;
  attribute float aSicht;
  attribute float aGroesse;
  varying vec3 vFarbe;
  varying float vForm;
  void main() {
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    gl_Position = projectionMatrix * mv;
    vFarbe = aFarbe; vForm = aForm;
    float abstand = max(-mv.z, 1e-6);
    gl_PointSize = aGroesse * clamp(uRef / abstand * 1.5, 0.45, 1.4) * uPixelRatio;
    if (aSicht <= 0.0) { gl_PointSize = 0.0; gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }
  }`,Tm=`
  varying vec3 vFarbe;
  varying float vForm;
  void main() {
    vec2 c = (gl_PointCoord - 0.5) * 2.0;
    float r = length(c);
    float a = 0.0;
    int form = int(vForm + 0.5);
    if (form == 0) a = smoothstep(0.16, 0.0, abs(r - 0.72));                                  // Ring
    else if (form == 1) a = max(smoothstep(0.14, 0.0, abs(r - 0.78)), smoothstep(0.45, 0.0, r)); // Ring + Kern
    else if (form == 2) a = max(smoothstep(0.16, 0.0, abs(c.x)), smoothstep(0.16, 0.0, abs(c.y))) * step(r, 0.95); // Kreuz
    else if (form == 3) a = smoothstep(0.16, 0.0, abs(abs(c.x) + abs(c.y) - 0.7));            // Raute
    else a = max(smoothstep(0.14, 0.0, abs(r - 0.75)), smoothstep(0.3, 0.1, r));            // Ring + Punkt
    if (a < 0.02) discard;
    gl_FragColor = vec4(vFarbe, a * 0.7);
  }`,Em=`
  varying vec2 vP;
  void main() { vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,Dm=`
  uniform float uStaerke;
  varying vec2 vP;
  void main() {
    float R = length(vP);
    float phi = atan(vP.y, vP.x);
    // Spiralarme: logarithmische Spiralen, Steigung 12°, nachlaufend (wie in der Demo-Galaxis)
    float arm = pow(0.5 + 0.5 * cos(4.0 * (phi - log(max(R, 1.0) / 3000.0) / tan(radians(12.0)))), 6.0);
    float scheibe = exp(-R / 3500.0) * smoothstep(16000.0, 11000.0, R);
    // Balken (−27° zur Linie Sonne–Zentrum; das nahe Ende zeigt zu positivem l)
    float w = radians(-27.0);
    vec2 b = vec2(cos(w) * vP.x + sin(w) * vP.y, -sin(w) * vP.x + cos(w) * vP.y);
    // Quadrat als Multiplikation: pow(x, 2.0) ist in GLSL für negative x UNDEFINIERT (je nach
    // Grafikkarte NaN -> schwarze Flecken, die der Bloom-Effekt zu Vielecken verschmiert)
    vec2 bq = b / vec2(2300.0, 700.0);
    float balken = exp(-dot(bq, bq));
    float kern = exp(-R / 600.0);
    vec3 farbe = vec3(0.35, 0.5, 0.95) * arm * scheibe * 1.4 + vec3(1.0, 0.82, 0.55) * (balken * 0.9 + kern * 1.2);
    float alpha = clamp((arm * scheibe * 0.8 + balken * 0.7 + kern + scheibe * 0.12) * uStaerke, 0.0, 1.0);
    gl_FragColor = vec4(farbe, alpha);
  }`,Om=`
  varying vec3 vRichtung;
  void main() {
    vRichtung = normalize(position);
    vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    // Tiefe fest in die Mitte legen: Beim Hineinzoomen ist near/far bis 1 : 25 Mio. – dann rundet
    // die Tiefe der Himmelskugel auf die ferne Grenze, und die GPU schneidet ganze Dreiecke weg
    // (schwarze Vielecke). Der Himmel wird ohne Tiefentest gezeichnet, die Tiefe ist also egal.
    gl_Position = vec4(p.xy, 0.0, p.w);
  }`,km=`
  uniform float uStaerke;
  varying vec3 vRichtung;
  float hash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
  float rauschen(vec3 x) {
    vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
               mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
  }
  float fbm(vec3 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * rauschen(p); p *= 2.03; a *= 0.5; } return s; }
  void main() {
    vec3 d = normalize(vRichtung);
    float b = asin(clamp(d.z, -1.0, 1.0));
    float l = atan(d.y, d.x);
    float bb = b / 0.17;                        // nicht pow(b/0.17, 2.0): b ist unter der Ebene negativ
    float band = exp(-bb * bb);
    float zentrum = 0.45 + 0.55 * pow(0.5 + 0.5 * cos(l), 2.0);
    float wolken = fbm(d * 5.0);
    float bs = b / 0.05;
    float staub = smoothstep(0.48, 0.78, fbm(d * 13.0 + 4.0)) * exp(-bs * bs);
    float hell = band * zentrum * (0.45 + 0.75 * wolken) * (1.0 - 0.7 * staub);
    vec3 kalt = vec3(0.22, 0.27, 0.48), warm = vec3(0.95, 0.80, 0.62);
    vec3 farbe = mix(kalt, warm, clamp(zentrum * band * 1.2, 0.0, 1.0));
    vec3 grund = vec3(0.006, 0.008, 0.02) + vec3(0.018, 0.010, 0.035) * fbm(d * 2.2);
    gl_FragColor = vec4(grund + farbe * hell * uStaerke, 1.0);
  }`,Am={uniforms:{tDiffuse:{value:null},uKnie:{value:Gp.knie},uGrenze:{value:Gp.grenze},uWeite:{value:Gp.weite}},vertexShader:`
    varying vec2 vUv;
    void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,fragmentShader:`
    uniform sampler2D tDiffuse; uniform float uKnie; uniform float uGrenze; uniform float uWeite;
    varying vec2 vUv;
    void main() {
      vec4 c = texture2D(tDiffuse, vUv);
      float l = max(c.r, max(c.g, c.b));
      if (l > uKnie) c.rgb *= (uKnie + (uGrenze - uKnie) * (1.0 - exp(-(l - uKnie) / uWeite))) / l;
      gl_FragColor = c;
    }`};function jm(e,t,n,r,i){let a=new ii(new Wr({map:om(e,t),blending:2,depthWrite:!1,transparent:!0,sizeAttenuation:!1}));a.scale.setScalar(n);let o=sm(r,`label label-sonne`);return o.center.set(i,.5),new jn().add(a,o)}var Mm=class{himmel;modell;raster=new jn;sonne=jm(`rgba(255,236,170,1)`,`rgba(255,180,60,0)`,.035,K(`ebenen.sonne`),-.15);sgra=jm(`rgba(255,210,150,1)`,`rgba(255,120,60,0)`,.03,K(`karte.sgra`),-.08);ortMarke=new jn;folgtSonne=!0;constructor(e){this.himmel=new Ci(new sa(1,64,32),new ga({vertexShader:Om,fragmentShader:km,uniforms:{uStaerke:{value:.35}},side:1,depthWrite:!1,depthTest:!1})),this.himmel.renderOrder=-10,this.himmel.frustumCulled=!1,this.modell=new Ci(new aa(16e3,128),new ga({vertexShader:Em,fragmentShader:Dm,uniforms:{uStaerke:{value:.5}},transparent:!0,depthWrite:!1,side:2,blending:2})),this.modell.visible=!1,this.modell.renderOrder=-5;let t=sm(K(`karte.schema`),`label label-hinweis`);t.position.set(0,-15500,0),this.modell.add(t),this.sgra.visible=!1,e.add(this.himmel,this.raster,this.modell,this.sonne,this.sgra,this.ortMarke)}fuehreNach(e,t){this.himmel.position.copy(e.position),this.himmel.scale.setScalar(e.far*.5),this.sonne.position.copy(t),this.folgtSonne&&this.raster.position.copy(t)}baueRaster(e,t,n){am(this.raster),this.raster.clear(),this.raster.position.copy(t),this.folgtSonne=t.lengthSq()<1e-6;let r=lm(e),i=new Ni({color:8095124,transparent:!0,opacity:.16,depthWrite:!1}),a=new Ni({color:0xa3adbb,transparent:!0,opacity:.3,depthWrite:!1});for(let t=r;t<=e+1e-6;t+=r){let n=Array.from({length:161},(e,n)=>{let r=n/160*Math.PI*2;return new V(Math.cos(r)*t,Math.sin(r)*t,0)});this.raster.add(new Vi(new Nr().setFromPoints(n),Math.abs(t-e)<r*.5?a:i));let o=sm(um(t),`label label-raster`);o.position.set(Math.cos(-.6)*t,Math.sin(-.6)*t,0),this.raster.add(o)}for(let t=0;t<360;t+=30){let n=t*Math.PI/180,a=new Nr().setFromPoints([new V(Math.cos(n)*r*.5,Math.sin(n)*r*.5,0),new V(Math.cos(n)*e,Math.sin(n)*e,0)]);this.raster.add(new Vi(a,i))}if(n){let t=[[0,K(`karte.zentrum`)],[90,K(`karte.drehrichtung`)],[180,K(`karte.antizentrum`)],[270,`l = 270°`]];for(let[n,r]of t){let t=n*Math.PI/180,i=sm(r,`label label-richtung`);i.position.set(Math.cos(t)*e*1.08,Math.sin(t)*e*1.08,0),this.raster.add(i)}}let o=new Vi(new Nr().setFromPoints([new V(0,0,-e*.6),new V(0,0,e*.6)]),i);this.raster.add(o);let s=sm(K(`karte.nordpol`),`label label-raster`);s.position.set(0,0,e*.62),this.raster.add(s)}zeigeRaster(e){this.raster.visible=e}setzeMilchstrasse(e){this.himmel.material.uniforms.uStaerke.value=e}zeigeSgrA(e,t){this.sgra.visible=e,t&&(this.sgra.position.copy(t),this.modell.position.copy(t))}zeigeModell(e,t){this.modell.visible=e,this.modell.material.uniforms.uStaerke.value=t}zeigeOrt(e,t){if(am(this.ortMarke),this.ortMarke.clear(),!e)return;let n=new ii(new Wr({map:om(`#f2a93b`,``,!0),sizeAttenuation:!1,depthTest:!1}));n.scale.setScalar(.05);let r=sm(t,`label label-ort`);r.center.set(-.1,.5),this.ortMarke.add(n,r),this.ortMarke.position.copy(e)}},Nm=class{szene;quelle;verbindungen=null;genaueBahn=null;faecher=null;verbindungsZeit=NaN;constructor(e,t){this.szene=e,this.quelle=t}fuehreNach(){this.verbindungsZeit!==this.quelle.bildJahre&&(this.verbindungsZeit=this.quelle.bildJahre,this.fuehreVerbindungenNach()),this.fuehreBahnPunktNach()}zeigeBahn(e){if(this.zeigeFaecher(null),this.genaueBahn){for(let e of[this.genaueBahn.linie,this.genaueBahn.punkt])this.szene.remove(e),e.geometry.dispose();this.genaueBahn=null}if(!e||e.length<2)return;let t=new Float32Array(e.length*3),n=new Float32Array(e.length*3),r=e[0][0],i=e[e.length-1][0];e.forEach((e,a)=>{t.set([e[1],e[2],e[3]],a*3);let o=e[0]>=0,s=1-.65*(o?e[0]/(i||1):e[0]/(r||-1));n.set(o?[+s,.62*s,.25*s]:[.35*s,.62*s,+s],a*3)});let a=new Nr;a.setAttribute(`position`,new vr(t,3)),a.setAttribute(`color`,new vr(n,3));let o=new Vi(a,new Ni({vertexColors:!0,transparent:!0,opacity:.85,depthTest:!1})),s=new Nr;s.setAttribute(`position`,new vr(new Float32Array(3),3));let c=new Zi(s,new Ki({color:0xffffff,size:9,sizeAttenuation:!1,depthTest:!1}));for(let e of[o,c])e.frustumCulled=!1,e.renderOrder=9,this.szene.add(e);this.genaueBahn={linie:o,punkt:c,punkte:e},this.fuehreBahnPunktNach()}zeigeFaecher(e){if(this.faecher&&=(this.szene.remove(this.faecher),this.faecher.children.forEach(e=>e.geometry.dispose()),null),!e?.length)return;let t=new jn,n=new Ni({color:0xbfd4ff,transparent:!0,opacity:.22,depthTest:!1});for(let r of e){let e=new Nr;e.setAttribute(`position`,new vr(new Float32Array(r.flat()),3));let i=new Vi(e,n);i.frustumCulled=!1,i.renderOrder=8,t.add(i)}this.szene.add(t),this.faecher=t}fuehreBahnPunktNach(){let e=this.genaueBahn;if(!e)return;let t=this.quelle.kosmisch?ld(e.punkte,this.quelle.bildJahre/1e6):null;e.punkt.visible=!!t,t&&(e.punkt.geometry.getAttribute(`position`).setXYZ(0,t.x,t.y,t.z),e.punkt.geometry.getAttribute(`position`).needsUpdate=!0)}zeigeVerbindungen(e){if(this.verbindungen&&=(this.szene.remove(this.verbindungen.linien),this.verbindungen.linien.geometry.dispose(),null),!e||!e.andere.length)return;let t=new Nr;t.setAttribute(`position`,new vr(new Float32Array(e.andere.length*6),3));let n=new Gi(t,new Ni({color:6211813,transparent:!0,opacity:.55,depthTest:!1}));n.frustumCulled=!1,n.renderOrder=8,this.szene.add(n),this.verbindungen={linien:n,...e},this.fuehreVerbindungenNach()}fuehreVerbindungenNach(){let e=this.verbindungen;if(!e)return;let t=e.linien.geometry.getAttribute(`position`),n=e=>e.index!==null&&e.index<this.quelle.anzahl?this.quelle.positionVon(e.index):new V(...e.pos),r=n(e.mitte);e.andere.forEach((e,i)=>{let a=n(e);t.setXYZ(2*i,r.x,r.y,r.z),t.setXYZ(2*i+1,a.x,a.y,a.z)}),t.needsUpdate=!0}},Pm=144,Fm=class{szene;punkte=null;objekte=[];sicht=new Float32Array;material=new ga({vertexShader:wm,fragmentShader:Tm,uniforms:{uPixelRatio:{value:1},uRef:{value:25}},transparent:!0,depthWrite:!1,depthTest:!1,blending:1});constructor(e){this.szene=e}lade(e,t){this.objekte=e;let n=e.length,r=new Float32Array(n*3),i=new Float32Array(n*3),a=new Float32Array(n),o=new Float32Array(n);this.sicht=new Float32Array(n).fill(1),e.forEach((e,n)=>{r.set([e.x,e.y,e.z],n*3),i.set(Kl(t(e)),n*3),a[n]=ym[e.typ]??0;let s=Number(e.extra.N??0);o[n]=e.typ===`kugelsternhaufen`?16:e.typ===`sternhaufen`?8+Math.min(8,Math.log2(1+s/20)*2):10});let s=new Nr;s.setAttribute(`position`,new vr(r,3)),s.setAttribute(`aFarbe`,new vr(i,3)),s.setAttribute(`aForm`,new vr(a,1)),s.setAttribute(`aGroesse`,new vr(o,1)),s.setAttribute(`aSicht`,new vr(this.sicht,1)),this.punkte&&(this.szene.remove(this.punkte),this.punkte.geometry.dispose()),this.punkte=new Zi(s,this.material),this.punkte.frustumCulled=!1,this.punkte.renderOrder=5,this.szene.add(this.punkte)}setzeSichtbar(e){this.punkte&&(this.objekte.forEach((t,n)=>this.sicht[n]=+!!e.has(t.typ)),this.punkte.geometry.getAttribute(`aSicht`).needsUpdate=!0)}setzePixelRatio(e){this.material.uniforms.uPixelRatio.value=e}fuehreNach(e,t,n){this.material.uniforms.uRef.value=e,this.punkte&&(this.punkte.visible=!(n&&Math.abs(t)>1e6))}finde(e,t,n){if(!this.punkte?.visible)return null;let r=new Float64Array(3),i=-1,a=Pm;return this.objekte.forEach((o,s)=>{if(!this.sicht[s]||!n(o.x,o.y,o.z,r))return;let c=(r[0]-e)**2+(r[1]-t)**2;c<a&&(a=c,i=s)}),i>=0?{objekt:this.objekte[i],abstand2:a}:null}},Im=class{gruppe=new jn;planeten=[];zeit=0;stern=-1;constructor(e){e.add(this.gruppe)}zeige(e,t,n,r){if(this.verstecke(),!t.length)return;this.stern=e;let i=[...t].sort((e,t)=>(e.pl_orbsmax??1)-(t.pl_orbsmax??1)),a=Math.max(...i.map(e=>e.pl_orbsmax??1)),o=e=>r*(.18+.82*Math.log10(1+e/.01)/Math.log10(1+a/.01)),s=new ii(new Wr({map:om(`rgb(${n.map(e=>Math.round(e*255)).join(`,`)})`,`rgba(0,0,0,0)`),blending:2,transparent:!0,depthWrite:!1}));s.scale.setScalar(r*.22),this.gruppe.add(s),i.forEach((e,t)=>{let n=o(e.pl_orbsmax??.1*(t+1)),i=Math.min(e.pl_orbeccen??0,.9),a=n*Math.sqrt(1-i*i),s=n*i,c=ql(e.pl_eqt),l=new Vi(new Nr().setFromPoints(Array.from({length:160},(e,t)=>{let r=t/159*Math.PI*2;return new V(n*Math.cos(r)-s,a*Math.sin(r),0)})),new Ni({color:c,transparent:!0,opacity:.45}));this.gruppe.add(l);let u=r*(.018+.016*Math.log10(1+(e.pl_rade??2))),d=new Ci(new sa(u,24,16),new di({color:new U(c).multiplyScalar(1.6)})),f=new Ci(new sa(u*3.5,8,6),new di({visible:!1}));d.add(f),d.userData.planet=e,f.userData.planet=e;let p=sm(e.pl_name,`label label-planet`);p.center.set(-.12,.5),d.add(p),this.gruppe.add(d);let m=3+5*Math.log10(1+(e.pl_orbper??365)/3);this.planeten.push({planet:e,mesh:d,treffer:f,a:n,b:a,c:s,phase:Math.random()*Math.PI*2,omega:Math.PI*2/m})});let c=sm(K(`karte.planetenSchema`),`label label-hinweis`);c.position.set(0,-r*1.15,0),this.gruppe.add(c)}verstecke(){am(this.gruppe),this.gruppe.clear(),this.planeten=[],this.stern=-1}hebeHervor(e){for(let t of this.planeten)t.mesh.scale.setScalar(t.planet.pl_name===e?1.8:1),t.mesh.children.find(e=>e instanceof Mp)?.element.classList.toggle(`aktiv`,t.planet.pl_name===e)}bewege(e,t){this.gruppe.position.copy(e),this.zeit+=t;for(let e of this.planeten){let t=e.phase+e.omega*this.zeit;e.mesh.position.set(e.a*Math.cos(t)-e.c,e.b*Math.sin(t),0)}}finde(e,t){if(!this.planeten.length)return null;let n=new ho;n.setFromCamera(e,t);let r=n.intersectObjects(this.planeten.flatMap(e=>[e.mesh,e.treffer]),!1);return r.length?r[0].object.userData.planet:null}};function Lm(e,t,n){return e+t*256+n*65536}function Rm(e,t){let n=(t-1)/2,r=-1,i=1/0;for(let a=0;a<t;a++)for(let o=0;o<t;o++){let s=(a*t+o)*4;if(e[s+3]===0)continue;let c=Lm(e[s],e[s+1],e[s+2]);if(c===0)continue;let l=(o-n)**2+(a-n)**2;l<i&&(i=l,r=c-1)}return r>=0?{index:r,abstand2:i}:null}var zm=`
  varying float vPickId;
  void main() {
    if (length(gl_PointCoord - 0.5) > 0.5) discard;
    float id = vPickId;
    gl_FragColor = vec4(mod(id, 256.0), mod(floor(id / 256.0), 256.0), floor(id / 65536.0), 255.0) / 255.0;
  }`,Bm=class{renderer;material;ziel;szene=new zn;punkte=null;puffer;kante;alteFarbe=new U;constructor(e,t,n=10){this.renderer=e,this.material=t,this.kante=2*Math.ceil(n*e.getPixelRatio())+1,this.ziel=new $t(this.kante,this.kante,{minFilter:a,magFilter:a,depthBuffer:!0,type:d,format:E,generateMipmaps:!1}),this.puffer=new Uint8Array(this.kante*this.kante*4)}setzeGeometrie(e){if(this.punkte&&this.szene.remove(this.punkte),this.punkte=null,e){if(e.getAttribute(`position`).count>0xffffff)throw Error(`Zu viele Sterne für 24-Bit-Picking.`);this.punkte=new Zi(e,this.material),this.punkte.frustumCulled=!1,this.szene.add(this.punkte)}}finde(e,t,n,r,i){if(!this.punkte)return null;let a=this.renderer.getPixelRatio(),o=this.kante;e.setViewOffset(Math.round(r*a),Math.round(i*a),Math.round(t*a-(o-1)/2),Math.round(n*a-(o-1)/2),o,o);let s=this.renderer.getRenderTarget(),c=this.renderer.getClearAlpha();this.renderer.getClearColor(this.alteFarbe);try{this.renderer.setRenderTarget(this.ziel),this.renderer.setClearColor(0,0),this.renderer.clear(!0,!0,!1),this.renderer.render(this.szene,e),this.renderer.readRenderTargetPixels(this.ziel,0,0,o,o,this.puffer)}finally{this.renderer.setRenderTarget(s),this.renderer.setClearColor(this.alteFarbe,c),e.clearViewOffset()}let l=Rm(this.puffer,o);return l?{index:l.index,abstand2:l.abstand2/(a*a)}:null}entsorge(){this.ziel.dispose()}},Vm=class{rechner;sonneBahn;einzeln=new Map;einzelnZeit=NaN;pos=new Float32Array;vel=new Float32Array;geladen=!1;orte=null;liest=!1;stand=0;zentrum;static moeglich(e){return _m.moeglich(e)}constructor(e,t,n){this.rechner=new _m(e,t,n),this.sonneBahn=new wd(t,n,_d(t,n,0,0,0,0,0,0)),this.zentrum=new V(hd(t,n).abstand,0,0)}setzeSterne(e,t){this.pos=e,this.vel=t,this.geladen=!1,this.orte=null,this.stand++,this.einzeln.clear()}setzeZeit(e){this.rechner.setzeZeit(e)}rechne(e){return!this.pos.length||(this.geladen||=(this.rechner.lade(this.pos,this.vel),!0),this.rechner.rechne(e))}get textur(){return this.rechner.ortTextur}get sichtbareZeit(){return this.rechner.sichtbareZeit}sonne(){return this.sonneBahn.ort(this.sichtbareZeit)}ort(e){if(!this.geladen){let t=this.pos,n=e*3;return{x:t[n],y:t[n+1],z:t[n+2]}}this.einzelnZeit!==this.sichtbareZeit&&(this.einzeln.clear(),this.einzelnZeit=this.sichtbareZeit);let t=this.einzeln.get(e);return t||(t=this.rechner.liesOrt(e),this.einzeln.set(e,t)),t}alleOrte(){return this.geladen||this.rechne(0),this.orte?.zeit!==this.sichtbareZeit&&(this.orte={zeit:this.sichtbareZeit,werte:this.rechner.liesOrte()}),this.orte.werte}letzteOrte(){if(this.geladen&&this.orte?.zeit!==this.sichtbareZeit&&!this.liest){let e=this.sichtbareZeit,t=this.stand;this.liest=!0,this.rechner.liesOrteNebenbei().then(n=>{t===this.stand&&(this.orte={zeit:e,werte:n})}).catch(e=>console.warn(`Orte konnten nicht gelesen werden:`,e)).finally(()=>{this.liest=!1})}return this.orte?.werte??null}entsorge(){this.rechner.entsorge()}},Hm=-1e6,Um=e=>({uZeit:{value:0},uPixelRatio:{value:e},uGroesse:{value:1},uRef:{value:25},uHell:{value:1},uMinPx:{value:1.1},uRingPx:{value:15},uRingDeckkraft:{value:.9},uFokusPx:{value:0},uFokusAnteil:{value:1},uMaus:{value:new B(Hm,Hm)},uAufloesung:{value:new B(1,1)},uModus:{value:0},uOrte:{value:null},uMarkerFarben:{value:Yl.map(()=>new U)}}),Wm=class{szene;renderer;regler;material;ringMaterial;punkte=null;ringe=null;picker=null;zeitachse=null;modus=`nah`;pos=new Float32Array;vel=new Float32Array;sicht=new Float32Array;marker=new Float32Array;hell=new Float32Array;ids=new eu(new BigInt64Array);anzahl=0;zeitJahre=0;constructor(e,t){this.szene=e,this.renderer=t,this.regler=Um(t.getPixelRatio()),this.material=new ga({vertexShader:bm,fragmentShader:Sm,uniforms:this.regler,transparent:!0,depthWrite:!1,blending:2});let n=()=>({...this.regler,uFokusPx:{value:0}});this.ringMaterial=new ga({vertexShader:bm,fragmentShader:Cm,uniforms:n(),transparent:!0,depthWrite:!1,depthTest:!1,blending:1});try{this.picker=new Bm(t,new ga({vertexShader:xm,fragmentShader:zm,uniforms:n(),depthTest:!0,depthWrite:!0,blending:0}))}catch(e){console.warn(`GPU-Picking nicht verfügbar, nutze CPU-Suche:`,e)}}nummer(e){return this.ids.at(e)}indexVon(e){return this.ids.indexOf(e)}lade(e,t,n){let r=e.anzahl;this.ids=e.id,this.anzahl=r,this.hell=n,this.pos=new Float32Array(r*3),this.vel=new Float32Array(r*3);for(let t=0;t<r;t++)this.pos[t*3]=e.x[t],this.pos[t*3+1]=e.y[t],this.pos[t*3+2]=e.z[t],this.vel[t*3]=e.vx[t]||0,this.vel[t*3+1]=e.vy[t]||0,this.vel[t*3+2]=e.vz[t]||0;this.sicht=new Float32Array(r).fill(1),this.marker=new Float32Array(r).fill(-1),this.zeitachse?.setzeSterne(this.pos,this.vel);let i=new Nr,a=(e,t,n)=>i.setAttribute(e,new vr(t,n));a(`position`,this.pos,3),a(`aVel`,this.vel,3),a(`aFarbe`,t,3),a(`aHell`,n,1),a(`aMarker`,this.marker,1),a(`aSicht`,this.sicht,1);let o=new Nr;for(let[e,t]of Object.entries(i.attributes))o.setAttribute(e,t);o.setIndex([]);for(let e of[this.punkte,this.ringe])e&&(this.szene.remove(e),e.geometry.dispose());this.punkte=new Zi(i,this.material),this.ringe=new Zi(o,this.ringMaterial),this.ringe.renderOrder=5;for(let e of[this.punkte,this.ringe])e.frustumCulled=!1,this.szene.add(e);this.picker?.setzeGeometrie(i)}attribut(e){return this.punkte?.geometry.getAttribute(e)}setzeFarben(e){let t=this.attribut(`aFarbe`);t&&(t.array.set(e),t.needsUpdate=!0)}setzeGroessen(e){let t=this.attribut(`aHell`);t&&e.length===this.anzahl&&(this.hell.set(e),t.needsUpdate=!0)}setzeMarker(e,t){if(!this.punkte||!this.ringe)return;this.marker.set(e),this.sicht.set(t);for(let e of[`aMarker`,`aSicht`])this.attribut(e).needsUpdate=!0;let n=[];for(let r=0;r<e.length;r++)e[r]>=0&&t[r]>0&&n.push(r);this.ringe.geometry.setIndex(new vr(Uint32Array.from(n),1))}setzeMarkerFarben(e){e.forEach((e,t)=>{let[n,r,i]=Kl(e);this.regler.uMarkerFarben.value[t].setRGB(n,r,i)})}setzeKraftfeld(e,t){return Vm.moeglich(this.renderer)?(this.zeitachse?.entsorge(),this.zeitachse=new Vm(this.renderer,e,t),this.zeitachse.setzeSterne(this.pos,this.vel),this.zeitachse.setzeZeit(this.zeitJahre/1e6),!0):!1}setzeZeitModus(e){this.modus=e,this.regler.uModus.value=+!!this.kosmisch}setzeZeit(e){this.zeitJahre=e,this.regler.uZeit.value=e,this.zeitachse?.setzeZeit(e/1e6)}get kosmisch(){return this.modus===`kosmisch`&&!!this.zeitachse}get zentrum(){return this.zeitachse?.zentrum??new V}get bildJahre(){return this.kosmisch?this.zeitachse.sichtbareZeit*1e6:this.zeitJahre}rechne(e){this.kosmisch&&(this.zeitachse.rechne(e),this.regler.uOrte.value=this.zeitachse.textur)}positionVon(e,t=new V){if(this.kosmisch){let n=this.zeitachse.ort(e);return t.set(n.x,n.y,n.z)}let n=this.zeitJahre*vm,r=e*3;return t.set(this.pos[r]+this.vel[r]*n,this.pos[r+1]+this.vel[r+1]*n,this.pos[r+2]+this.vel[r+2]*n)}sonnePosition(e=new V){if(!this.kosmisch)return e.set(0,0,0);let t=this.zeitachse.sonne();return e.set(t.x,t.y,t.z)}ortVieler(e){if(!this.kosmisch)return(e,t)=>this.positionVon(e,t);let t=e?this.zeitachse.alleOrte():this.zeitachse.letzteOrte();return t?(e,n)=>n.fromArray(t,e*4):(e,t)=>t.fromArray(this.pos,e*3)}setzePixelRatio(e){this.regler.uPixelRatio.value=e}belichtungsEingabe(e,t,n){e.updateMatrixWorld();let r=this.regler;return{pos:this.pos,hell:this.hell,sicht:this.sicht,marker:this.marker,anzahl:this.anzahl,kamera:e,uRef:r.uRef.value,uGroesse:r.uGroesse.value,pixelRatio:r.uPixelRatio.value,breite:t,hoehe:n,ort:this.ortVieler(!1)}}setzeFokus(e){this.regler.uFokusPx.value=e*this.renderer.getPixelRatio()}setzeMaus(e,t,n,r,i){let a=this.regler,o=this.renderer.getPixelRatio();a.uMaus.value.set(e*o,(r-t)*o),a.uAufloesung.value.set(n*o,r*o),a.uFokusPx.value>0&&this.anzahl&&(a.uFokusAnteil.value=Qp(Zp(this.belichtungsEingabe(i,n,r),e,t,a.uFokusPx.value/o)))}mausWeg(){this.regler.uMaus.value.set(Hm,Hm)}sterneIm(e,t,n,r){let i=im(e,t,n),a=this.ortVieler(!0),o=new V,s=new Float64Array(3),c=[];for(let e=0;e<this.anzahl;e++)this.sicht[e]<.5||(a(e,o),i(o.x,o.y,o.z,s)&&s[0]>=0&&s[1]>=0&&s[0]<=t&&s[1]<=n&&r(s[0],s[1])&&c.push(e));return c}finde(e,t,n,r,i){if(this.picker&&this.punkte)try{let a=this.picker.finde(e,t,n,r,i);return a&&a.index<this.anzahl?a:null}catch(e){console.warn(`GPU-Picking fehlgeschlagen, wechsle auf CPU-Suche:`,e),this.picker=null}return this.findeCpu(t,n,im(e,r,i))}findeCpu(e,t,n){let r=new V,i=new Float64Array(3),a=this.ortVieler(!0),o=-1,s=1/0;for(let c=0;c<this.anzahl;c++){if(this.sicht[c]<.5||(a(c,r),!n(r.x,r.y,r.z,i)))continue;let l=(i[0]-e)**2+(i[1]-t)**2,u=this.marker[c]>=0?196:100,d=l+i[2]*1e-6;l<u&&d<s&&(s=d,o=c)}return o>=0?{index:o,abstand2:s}:null}};function Gm(e,t=1){let n=new ii(new Wr({map:om(e,``,!0),sizeAttenuation:!1,depthTest:!1,transparent:!0,opacity:t}));return n.renderOrder=10,n.visible=!1,n}var Km=class{behaelter;renderer;kamera=new qa(55,1,.005,2e4);steuerung;szene=new zn;komposition;beschriftungen=new Rp;letztesBild=performance.now();kulisse;sterne;objekte;linien;system;fuehrung;belichtung;auswahlRing=Gm(`#5ec8e5`);hoverRing=Gm(`#ffffff`,.55);radius=60;auswahl=-1;auswahlObjekt=null;hover=-1;onHover=()=>{};onHoverPlanet=()=>{};onHoverObjekt=()=>{};onKlick=()=>{};onInteraktion=()=>{};onKameraRuhe=()=>{};constructor(e){this.behaelter=e,this.renderer=new jl({antialias:!0,powerPreference:`high-performance`}),this.renderer.setPixelRatio(Math.min(window.devicePixelRatio,2)),this.renderer.toneMapping=7,this.renderer.toneMappingExposure=1,this.beschriftungen.domElement.className=`label-ebene`,e.append(this.renderer.domElement,this.beschriftungen.domElement),this.kamera.up.set(0,0,1),this.kamera.position.set(-70,-95,60),this.steuerung=new ap(this.kamera,this.renderer.domElement),this.steuerung.enableDamping=!0,this.steuerung.dampingFactor=.07,this.steuerung.rotateSpeed=.6,this.steuerung.zoomSpeed=1.15,this.steuerung.minDistance=.05,this.steuerung.autoRotateSpeed=.35,this.steuerung.addEventListener(`start`,()=>{this.fuehrung.brichFlugAb(),this.onInteraktion()});let t=0;this.steuerung.addEventListener(`end`,()=>{clearTimeout(t),t=window.setTimeout(()=>this.onKameraRuhe(),700)}),this.kulisse=new Mm(this.szene),this.sterne=new Wm(this.szene,this.renderer),this.objekte=new Fm(this.szene),this.linien=new Nm(this.szene,this.sterne),this.system=new Im(this.szene),this.fuehrung=new dm(this.kamera,this.steuerung,this.sterne),this.fuehrung.onAngekommen=()=>this.onKameraRuhe(),this.szene.add(this.auswahlRing,this.hoverRing),this.komposition=new Ep(this.renderer),this.komposition.addPass(new kp(this.szene,this.kamera)),this.komposition.addPass(new Cp(Am));let n=new jp(new B(256,256),.6,.4,.55);this.komposition.addPass(n),this.komposition.addPass(new Op),this.belichtung=new tm(this.sterne.regler,n),this.verbindeMaus(),new ResizeObserver(()=>this.groesseAnpassen()).observe(e),this.groesseAnpassen(),this.renderer.setAnimationLoop(()=>this.zeichne())}ladeSterne(e,t,n,r,i=!0){this.radius=t;let a=this.fuehrung.merkeFolge(!i);this.sterne.lade(e,n,r),a(),this.steuerung.maxDistance=Math.max(t*8,6e4),this.belichtung.neuSchaetzen(!0),this.waehle(-1),this.setzeHover(-1),i&&this.system.verstecke()}setzeFarben(e){this.sterne.setzeFarben(e)}setzeGroessen(e){this.sterne.setzeGroessen(e),this.belichtung.neuSchaetzen()}setzeMarker(e,t){this.sterne.setzeMarker(e,t)}setzeMarkerFarben(e){this.sterne.setzeMarkerFarben(e)}sterneIm(e){let t=this.renderer.domElement;return this.sterne.sterneIm(this.kamera,t.clientWidth,t.clientHeight,e)}setzeKraftfeld(e,t){return this.sterne.setzeKraftfeld(e,t)}setzeZeitModus(e){this.sterne.setzeZeitModus(e)}setzeZeit(e){this.sterne.setzeZeit(e)}get zeitJahre(){return this.sterne.zeitJahre}ladeObjekte(e,t){this.objekte.lade(e,t)}setzeObjektSichtbar(e){this.objekte.setzeSichtbar(e)}zeigeBahn(e){this.linien.zeigeBahn(e)}zeigeFaecher(e){this.linien.zeigeFaecher(e)}zeigeVerbindungen(e){this.linien.zeigeVerbindungen(e)}zeigeSystem(e,t,n){this.system.zeige(e,t,n,this.systemGroesse)}versteckeSystem(){this.system.verstecke()}hebePlanetHervor(e){this.system.hebeHervor(e)}get systemGroesse(){return Math.min(Math.max(this.radius*.012,.35),1.5)}zeigeSgrA(e,t){this.kulisse.zeigeSgrA(e,t)}zeigeModell(e,t=.5){this.kulisse.zeigeModell(e,t)}zeigeOrt(e,t=``){this.kulisse.zeigeOrt(e,t)}setzeRaster(e){this.kulisse.zeigeRaster(e)}setzeMilchstrasse(e){this.kulisse.setzeMilchstrasse(e)}setzeGroesse(e){this.sterne.regler.uGroesse.value=e}setzeLeuchten(e){this.belichtung.setzeLeuchten(e)}setzeHelligkeit(e){this.belichtung.setzeHelligkeit(e)}setzeFokus(e,t=70){this.sterne.setzeFokus(e?t:0)}setzeAutoRotation(e){this.steuerung.autoRotate=e}waehle(e){this.auswahl=e,this.auswahlObjekt=null,this.auswahlRing.visible=e>=0}waehleObjekt(e){this.auswahl=-1,this.auswahlObjekt=e,this.auswahlRing.visible=!!e}setzeHover(e){this.hover=e,this.hoverRing.visible=e>=0&&e!==this.auswahl}get ziel(){return this.steuerung.target.clone()}get kameraAbstand(){return this.fuehrung.abstand}setzeKameraAnker(e){this.fuehrung.setzeAnker(e)}setzeZentrum(e,t,n,r=!0){this.kulisse.baueRaster(t,e,n);let i=t;r&&this.fuehrung.fliege(e.clone().add(new V(-1.05*i,-1.45*i,.85*i)),e.clone(),2e3)}fliegeZu(e,t){this.fliegeZuPunkt(this.sterne.positionVon(e),t??Math.max(Math.min(this.kameraAbstand,this.radius)*.06,1.2),e)}fliegeZuPunkt(e,t,n=-1){this.fuehrung.fliegeZuPunkt(e,t,n)}verbindeMaus(){let e=this.renderer.domElement,t=null,n=!1,r={x:0,y:0};e.addEventListener(`pointerdown`,e=>{t={x:e.clientX,y:e.clientY}}),e.addEventListener(`pointerup`,e=>{t&&Math.hypot(e.clientX-t.x,e.clientY-t.y)<5&&this.onKlick(this.waehleBei(e.clientX,e.clientY)),t=null}),e.addEventListener(`pointermove`,t=>{r={x:t.clientX,y:t.clientY};let i=e.getBoundingClientRect();this.sterne.setzeMaus(t.clientX-i.left,t.clientY-i.top,i.width,i.height,this.kamera),n||t.buttons||(n=!0,requestAnimationFrame(()=>{n=!1;let t=this.waehleBei(r.x,r.y);this.onHoverPlanet(t?.typ===`planet`?t.planet:null,r.x,r.y),this.onHoverObjekt(t?.typ===`objekt`?t.objekt:null,r.x,r.y),this.setzeHover(t?.typ===`stern`?t.index:-1),e.style.cursor=t?`pointer`:``,t?.typ!==`planet`&&t?.typ!==`objekt`&&this.onHover(this.hover,r.x,r.y)}))}),e.addEventListener(`pointerleave`,()=>{this.sterne.mausWeg(),this.setzeHover(-1),this.onHover(-1,0,0),this.onHoverPlanet(null,0,0),this.onHoverObjekt(null,0,0)})}waehleBei(e,t){let{left:n,top:r,width:i,height:a}=this.renderer.domElement.getBoundingClientRect(),o=e-n,s=t-r,c=this.system.finde(new B(o/i*2-1,-(s/a)*2+1),this.kamera);if(c)return{typ:`planet`,planet:c};let l=this.objekte.finde(o,s,im(this.kamera,i,a)),u=this.sterne.finde(this.kamera,o,s,i,a);return l&&l.abstand2<=(u?.abstand2??1/0)?{typ:`objekt`,objekt:l.objekt}:u?{typ:`stern`,index:u.index}:null}groesseAnpassen(){let e=this.behaelter.clientWidth,t=this.behaelter.clientHeight;if(!e||!t)return;this.kamera.aspect=e/t,this.kamera.updateProjectionMatrix();for(let n of[this.renderer,this.komposition,this.beschriftungen])n.setSize(e,t);let n=this.renderer.getPixelRatio();this.sterne.setzePixelRatio(n),this.objekte.setzePixelRatio(n)}zeichne(){let e=performance.now(),t=Math.min((e-this.letztesBild)/1e3,.1);this.letztesBild=e,this.sterne.rechne(t),this.fuehrung.bewege(e,this.kulisse.folgtSonne);let n=this.kameraAbstand,r=Math.max(n*.2,.05);this.kamera.near=Math.max(n*5e-4,1e-4),this.kamera.far=Math.max(n*200,1e5),this.kamera.updateProjectionMatrix(),this.sterne.regler.uRef.value=r,this.belichtung.regle(e,t,()=>this.sterne.belichtungsEingabe(this.kamera,this.behaelter.clientWidth,this.behaelter.clientHeight)),this.objekte.fuehreNach(r,this.sterne.bildJahre,this.sterne.kosmisch),this.linien.fuehreNach(),this.kulisse.fuehreNach(this.kamera,this.sterne.sonnePosition()),this.fuehreRingeNach(e,t),this.system.stern>=0&&this.system.bewege(this.sterne.positionVon(this.system.stern),t),this.komposition.render(),this.beschriftungen.render(this.szene,this.kamera)}fuehreRingeNach(e,t){let n=this.auswahlObjekt;n?this.auswahlRing.position.set(n.x,n.y,n.z):this.auswahl>=0&&this.sterne.positionVon(this.auswahl,this.auswahlRing.position),this.auswahlRing.scale.setScalar(.045+Math.sin(e/260)*.004),this.auswahlRing.material.rotation+=t*.6,this.hover>=0&&(this.sterne.positionVon(this.hover,this.hoverRing.position),this.hoverRing.scale.setScalar(.032))}},qm={wahrscheinlich_artefakt:`var(--alarm)`,wahrscheinlich_natuerlich:`var(--ok)`,ungeklaert:`var(--signal)`,unvollstaendig:`var(--text-3)`},Jm={ok:[`✓`,`var(--ok)`],hinweis:[`!`,`var(--signal)`],warnung:[`✕`,`var(--alarm)`],unbekannt:[`?`,`var(--text-3)`]},Ym=class{k;kandidaten=new Map;statusWerte={};zustand={laeuft:!1,meldung:``,fertig:0,gesamt:0};timer=0;panel=null;constructor(e){this.k=e}async init(){q(`#pr-uebernehmen`).addEventListener(`click`,()=>this.uebernehmen()),q(`#pr-pruefen`).addEventListener(`click`,()=>this.pruefen()),q(`#pr-filter`).addEventListener(`change`,()=>this.zeigeListe()),q(`#pr-herkunft`).addEventListener(`change`,()=>this.ansichtGewechselt()),await this.laden()}hat(e){return this.kandidaten.has(e)}ansichtGewechselt(){this.zeigeUebersicht(),this.zeigeListe()}passtHerkunft(e){let t=q(`#pr-herkunft`).value;if(t===`alle`)return!0;if(t===`echt`)return!e.demo;if(t===`demo`)return e.demo;let n=this.k.herkunft();return!n||n.demo===e.demo}sichtbare(){return[...this.kandidaten.values()].filter(e=>this.passtHerkunft(e))}async laden(){try{let e=await xu.liste();this.kandidaten=new Map(e.kandidaten.map(e=>[e.source_id,e])),this.statusWerte=e.status_werte,this.zustand=e.pruefung}catch(e){q(`#pr-meldung`).textContent=K(`pruefui.ladeFehler`,{fehler:e.message});return}this.zeigeUebersicht(),this.zeigeListe(),this.panel&&this.imPanel(this.panel.el,this.panel.id,this.panel.hatTreffer,this.panel.quelle),clearTimeout(this.timer),this.zustand.laeuft&&(this.timer=window.setTimeout(()=>this.laden(),1500))}zeigeUebersicht(){let e=this.sichtbare(),t=this.kandidaten.size-e.length,n=t=>e.filter(e=>e.pruefung?.urteil.kategorie===t).length,r=e.filter(e=>!e.pruefung).length,i=[[K(`pruefui.artefakt`),n(`wahrscheinlich_artefakt`),qm.wahrscheinlich_artefakt],[K(`pruefui.natuerlich`),n(`wahrscheinlich_natuerlich`),qm.wahrscheinlich_natuerlich],[K(`pruefui.ungeklaert`),n(`ungeklaert`),qm.ungeklaert],[K(`pruefui.ungeprueft`),r+n(`unvollstaendig`),qm.unvollstaendig]];q(`#pr-uebersicht`).innerHTML=i.map(([e,t,n])=>`<div class="pr-zelle" style="border-top-color:${n}"><b>${Y(t)}</b><span>${e}</span></div>`).join(``),q(`#pr-meldung`).innerHTML=this.zustand.laeuft?`<span class="lade-text">${X(this.zustand.meldung)}</span>`:X(this.zustand.meldung||K(`pruefui.inListe`,{n:e.length}))+(t?` <span class="kleingedruckt">${K(`pruefui.ausgeblendet`,{n:t})}</span>`:``),q(`#pr-pruefen`).disabled=this.zustand.laeuft}zeigeListe(){let e=q(`#pr-filter`).value,t=this.sichtbare().filter(t=>e===`alle`?!0:e===`ungeprueft`?!t.pruefung:e.startsWith(`u:`)?t.pruefung?.urteil.kategorie===e.slice(2):t.status===e);q(`#pr-liste`).innerHTML=t.map(e=>{let t=e.pruefung?.urteil,n=t?qm[t.kategorie]:`var(--text-3)`,r=e.detektoren.map(e=>`<i style="background:${Hl[e]}" title="${X(this.k.detektorTitel(e))}"></i>`).join(``);return`<div class="zeile pr-zeile" data-kandidat="${e.source_id}" style="border-left-color:${n}">
        <span class="id">${X(e.name??e.source_id)}</span>
        <span class="wert" style="color:${n}">${X(t?.titel??K(`pruefui.ungeprueftKlein`))}</span>
        <span class="neben"><span class="pr-tags">${r}</span>${e.demo?`DEMO · `:``}${J(e.werte.distanz_pc,1)} pc · ${X(e.status_text)}${e.notiz?` · ✎`:``}</span>
      </div>`}).join(``)||`<p class="kleingedruckt">${K(`pruefui.leer`)}</p>`,document.querySelectorAll(`[data-kandidat]`).forEach(e=>e.addEventListener(`click`,()=>{let t=this.kandidaten.get(e.dataset.kandidat);this.k.waehleId(t.source_id)||this.k.zeigeOrt(t)}))}async uebernehmen(){let e=this.k.irTreffer();if(!e||!e.ids.length){this.k.meldung(K(`pruefui.keineIr`));return}let t=await xu.hinzufuegen(e.ids.slice(0,500),e.quelle);this.k.meldung(K(t.vorhanden?`meldung.prueflisteNeuVorhanden`:`meldung.prueflisteNeu`,{neu:t.neu,vorhanden:t.vorhanden})),await this.laden()}async pruefen(e){try{this.zustand=await xu.pruefen(e),this.zustand.laeuft||this.k.meldung(this.zustand.meldung||K(`pruefui.nichts`))}catch(e){this.k.meldung(K(`pruefui.nichtGestartet`,{fehler:e.message}),!0)}await this.laden()}imPanel(e,t,n,r){if(!e)return;this.panel={el:e,id:t,hatTreffer:n,quelle:r};let i=this.kandidaten.get(t);if(!i){e.innerHTML=n?`<h3>${K(`pruefui.titel`)}</h3><button class="knopf breit" data-pr="hinzu">${K(`pruefui.hinzu`)}</button>`:``,e.querySelector(`[data-pr="hinzu"]`)?.addEventListener(`click`,async()=>{await xu.hinzufuegen([t],r),await this.laden(),this.pruefen([t])});return}let a=i.pruefung,o=a?.urteil,s=(a?.checks??[]).map(e=>{let[t,n]=Jm[e.stufe];return`<div class="pr-check"><span style="color:${n}">${t}</span><div><b>${X(e.titel)}</b><small>${X(e.text)}</small></div></div>`}).join(``);e.innerHTML=`<h3>${K(`pruefui.titel`)}</h3>
      ${o?`<div class="pr-urteil" style="border-left-color:${qm[o.kategorie]}">
               <b style="color:${qm[o.kategorie]}">${X(o.titel)}</b><p>${X(o.text)}</p>
               ${o.gruende.length?`<p class="kleingedruckt">${K(`pruefui.ausschlaggebend`,{liste:o.gruende.map(X).join(`, `)})}</p>`:``}
             </div>`:`<div class="pr-urteil"><b>${K(`pruefui.nochNicht`)}</b></div>`}
      ${a?.hinweis?`<div class="hinweis">${X(a.hinweis)}</div>`:``}
      ${s?`<div class="pr-checks">${s}</div>`:``}
      <label class="feld-label">${K(`pruefui.entscheidung`)}</label>
      <div class="pr-status">${Object.entries(this.statusWerte).map(([e,t])=>`<button data-status="${e}" class="${i.status===e?`aktiv`:``}">${X(t)}</button>`).join(``)}</div>
      <label class="feld-label">${K(`pruefui.notiz`)}</label>
      <textarea class="pr-notiz" rows="3" placeholder="${K(`pruefui.notizBeispiel`)}">${X(i.notiz)}</textarea>
      <div class="knopf-reihe">
        <button class="knopf" data-pr="pruefen" ${this.zustand.laeuft?`disabled`:``}>${K(a?`pruefui.neuPruefen`:`pruefui.jetztPruefen`)}</button>
        <button class="knopf" data-pr="weg">${K(`pruefui.entfernen`)}</button>
      </div>
      ${i.geprueft_am?`<p class="kleingedruckt">${K(`pruefui.geprueftAm`,{zeit:X(new Date(i.geprueft_am).toLocaleString(du()))})}</p>`:``}`,e.querySelectorAll(`[data-status]`).forEach(i=>i.addEventListener(`click`,async()=>{this.kandidaten.set(t,await xu.aendern(t,{status:i.dataset.status})),this.zeigeListe(),this.zeigeUebersicht(),this.imPanel(e,t,n,r)}));let c=e.querySelector(`.pr-notiz`),l=0;c.addEventListener(`input`,()=>{clearTimeout(l),l=window.setTimeout(async()=>{this.kandidaten.set(t,await xu.aendern(t,{notiz:c.value})),this.zeigeListe()},600)}),e.querySelector(`[data-pr="pruefen"]`)?.addEventListener(`click`,()=>this.pruefen([t])),e.querySelector(`[data-pr="weg"]`)?.addEventListener(`click`,async()=>{await xu.loeschen(t),await this.laden()})}panelGeschlossen(){this.panel=null}},Xm=`gaia-scanner:gestartet`,Q={konfig:null,ansicht:null,planetenJeStern:new Map,ebenen:new Set([`infrarot_ueberschuss`,`schnelllaeufer`,`hr_sonderlinge`,`planeten`]),nurMarkierte:!1,unzuverlaessigAus:!1,hervorgehoben:null,farbmodus:`stern`,groessenmodus:`helligkeit`,auswahl:-1,auswahlToken:0};pu(),q(`#sprache-knopf`).addEventListener(`click`,()=>fu(uu===`de`?`en`:`de`));var $=new Km(q(`#karte`));$.setzeMarkerFarben(Yl);var Zm=new Bf($),Qm=new Jf(q(`#hr`));Su(`input[type="range"]`).forEach(e=>{wu(e),e.addEventListener(`input`,()=>wu(e))}),id(),Su(`[data-reiter]`).forEach(e=>e.addEventListener(`click`,()=>$m(e.dataset.reiter)));function $m(e){Su(`[data-reiter]`).forEach(t=>t.classList.toggle(`aktiv`,t.dataset.reiter===e)),Su(`[data-inhalt]`).forEach(t=>t.classList.toggle(`aktiv`,t.dataset.inhalt===e)),e===`argus`&&ah.geoeffnet()}function eh(e){let t=Q.ansicht?.feld.id.indexOf(e)??-1;return t>=0?t:void 0}function th(e,t){let n=!t.kamera&&Q.auswahl>=0&&Q.ansicht?Q.ansicht.feld.id.at(Q.auswahl):null,r=Q.ansicht?.demo!==e.demo||Q.ansicht?.release!==e.release;Q.ansicht=e,r&&ih.ansichtGewechselt();let i=e.feld;Q.planetenJeStern=new Map;for(let t of e.planeten){let e=Q.planetenJeStern.get(t.stern_id)??[];e.push(t),Q.planetenJeStern.set(t.stern_id,e)}if($.ladeSterne(i,e.radius,lh(),Zu(i,Q.groessenmodus),t.kamera),Q.hervorgehoben=null,$.zeigeVerbindungen(null),$.zeigeBahn(null),q(`#hr-reset`).classList.add(`versteckt`),uh(),Qm.setzeDaten(i,e=>$l(i.bp_rp[e],i.flags[e])),t.kamera)$.setzeZentrum(t.zentrum??new V,t.rasterRadius??e.radius,t.mitRichtungen??!0),_h(),Zm.setzeZeit(0);else{Q.auswahl=-1;let e=n?eh(n):void 0;if(e!==void 0){Q.auswahl=e,$.waehle(e),Qm.setzeAuswahl(e);let t=Q.planetenJeStern.get(n);t?.length&&$.zeigeSystem(e,t,zl(i.bp_rp[e]))}}q(`#willkommen`).classList.add(`versteckt`),document.body.classList.remove(`ohne-daten`),q(`#hr-karte`).classList.remove(`versteckt`),q(`#zeitleiste`).classList.remove(`versteckt`),q(`#suchfeld`).disabled=!1;let a=0;for(let e=0;e<i.anzahl;e++)i.rv_bekannt[e]||a++;Zm.setzeOhneRv(Math.round(a/Math.max(1,i.anzahl)*100)),nh()}function nh(){let e=Q.ansicht?.feld;e&&od(Q.konfig,e,Q.planetenJeStern.size,Q.ebenen,uh,ah.vorhanden)}var rh=new pf({karte:$,zeigeAnsicht:th,waehleStern:(e,t,n)=>fh(e,t,n),waehleObjekt:(e,t)=>hh(e,t),indexVon:eh,meldung:Cu,plakette:(e,t)=>sh(e,t),aktiv:()=>!0}),ih=new Ym({herkunft:()=>Q.ansicht?{demo:Q.ansicht.demo,release:Q.ansicht.release}:null,irTreffer:()=>{let e=Q.ansicht;if(!e)return null;let t=[];for(let n=0;n<e.feld.anzahl;n++)e.feld.flags[n]&1&&t.push(e.feld.id.at(n));return{ids:t,quelle:e.kandidatQuelle}},waehleId:e=>{let t=eh(e);return t!==void 0&&(fh(t,!0),!0)},zeigeOrt:e=>{let t=e.werte;if(typeof t.x==`number`){let n=new V(t.x,t.y,t.z);$.zeigeOrt(n,e.name??e.source_id),$.fliegeZuPunkt(n,Math.max(n.length()*.05,5))}Cu(K(`meldung.kandidatNichtGeladen`))},meldung:Cu,detektorTitel:e=>Q.konfig?.detektoren[e]?.titel??e}),ah=new Hu({oeffne:async e=>{let t=eh(e);t===void 0?await Eh(e):await fh(t,!0)},hebeHervor:e=>{let t=Q.ansicht?.feld;if(!t)return 0;let n=new Set(e.map(BigInt)),r=new Set;for(let e=0;e<t.anzahl&&r.size<n.size;e++)n.has(t.id.werte[e])&&r.add(e);return r.size&&bh(r),r.size},ebene:{an:()=>Q.ebenen.has(`argus`),schalte:e=>{e?Q.ebenen.add(`argus`):Q.ebenen.delete(`argus`),nh(),uh()}},demo:()=>Q.ansicht?.demo===!0,detektorTitel:e=>Q.konfig?.detektoren[e]?.titel??e,meldung:Cu});function oh(){try{localStorage.setItem(Xm,`1`)}catch{}q(`#willkommen`).classList.add(`versteckt`),Zm.spiele(!1),_h(),$m(`g-daten`),$.zeigeSgrA(!0,rh.sgraPosition);let e=rh.aktivieren();return ch(),e}function sh(e,t,n=!1){let r=q(`#status-plakette`);r.classList.toggle(`leer`,n),r.classList.toggle(`demo`,t),r.innerHTML=e}function ch(){let e=q(`#export-knopf`);Q.ansicht?(e.removeAttribute(`href`),e.onclick=e=>{e.preventDefault(),rh.exportieren()},e.classList.remove(`deaktiviert`)):e.classList.add(`deaktiviert`)}function lh(){let e=Q.ansicht.feld,{farben:t,bereich:n}=Yu(e,Q.farbmodus);for(let n=0;n<e.anzahl;n++)e.flags[n]&16&&t.set(Zl,n*3);return ad(Q.farbmodus,n),t}function uh(){if(!Q.ansicht)return;let{marker:e,sicht:t}=Ql(Q.ansicht.feld,Q);$.setzeMarker(e,t)}function dh(e){let t=Q.ansicht,n=Q.planetenJeStern.get(t.feld.id.at(e));return n?.length?n[0].hostname:`Gaia ${t.release.toUpperCase()} ${t.feld.id.at(e)}`}async function fh(e,t,n){let r=Q.ansicht;if(!r||e<0){_h();return}let i=r.feld;Q.auswahl=e;let a=++Q.auswahlToken;$.waehle(e),Qm.setzeAuswahl(e),Su(`.zeile`).forEach(t=>t.classList.toggle(`aktiv`,t.dataset.id===i.id.at(e)));let o=Q.planetenJeStern.get(i.id.at(e))??[];o.length?$.zeigeSystem(e,o,zl(i.bp_rp[e])):$.versteckeSystem(),t&&$.fliegeZu(e,o.length?$.systemGroesse*3:void 0);let s=gh();s.innerHTML=`<div class="kopfbereich"><div class="objekt-art">${K(`panel.stern`)}</div><div class="objekt-name">${X(dh(e))}</div><div class="lade-text">${K(`panel.ladeDetails`)}</div></div>`;let c=ah.lade(i.id.at(e),r.demo?`demo`:`dr4`);try{let t=await r.stern(i.id.at(e));if(a!==Q.auswahlToken)return;let l=Gd(s,t,dh(e),{schliessen:_h,fliegen:()=>$.fliegeZu(e),planet:e=>mh(e)});if(ah.imPanel(s.querySelector(`#p-argus`),i.id.at(e),c,t.treffer.map(e=>e.detektor),()=>a===Q.auswahlToken,i),ph(s,i,e,a,r,t.treffer.length>0),n){let e=o.find(e=>e.pl_name.toLowerCase()===n.toLowerCase());e&&mh(e)}r.live(i.id.at(e)).then(e=>{a===Q.auswahlToken&&l(e)}).catch(e=>{a===Q.auswahlToken&&l(e)})}catch(e){a===Q.auswahlToken&&(s.innerHTML=`<div class="kopfbereich"><div class="fehlerbox">${X(e.message)}</div></div>`)}}function ph(e,t,n,r,i,a){ih.imPanel(e.querySelector(`#p-pruefung`),t.id.at(n),a,i.kandidatQuelle);let o={hebeHervor:bh,meldung:Cu,verbinde:(e,t)=>$.zeigeVerbindungen({mitte:e,andere:t}),waehleStern:e=>fh(e,!0),zeigeOrt:(e,t,n)=>{let r=new V(...e);$.zeigeOrt(r,t),$.fliegeZuPunkt(r,n??Math.max(r.length()*.05,3))}},s=e.querySelector(`#p-mitbeweger`);s&&bf(s,t,n,{standard:i.mitbeweger.standard,suche:(e,r)=>i.mitbeweger.suche(t.id.at(n),e,r)},o);let c=e.querySelector(`#p-gruppen`);c&&Vf(c,t,{standard:i.gruppen.standard,suche:e=>i.gruppen.suche(t.id.at(n),e),aktiv:()=>r===Q.auswahlToken},o);let l=e.querySelector(`#p-lichtkurve`);l&&!i.demo&&Nf(l,()=>i.lichtkurve(t.id.at(n)),()=>r===Q.auswahlToken);let u=e.querySelector(`#p-bahn`);u&&Tf(u,()=>i.bahn(t.id.at(n)),{zeige:e=>$.zeigeBahn(e),zeigeFaecher:e=>$.zeigeFaecher(e),aktiv:()=>r===Q.auswahlToken})}function mh(e){let t=eh(e.stern_id);t!==void 0&&(Q.auswahl===t?(Q.auswahlToken++,$.hebePlanetHervor(e.pl_name),qd(gh(),e,dh(t),{schliessen:_h,fliegen:()=>$.fliegeZu(t),planet:mh,zurueck:()=>{$.hebePlanetHervor(null),fh(t,!1)}})):fh(t,!0,e.pl_name))}function hh(e,t){Q.auswahl=-1,Q.auswahlToken++,$.versteckeSystem(),$.waehleObjekt(e),Qm.setzeAuswahl(-1);let n=new V(e.x,e.y,e.z),r=Math.max(e.distanz_pc*.05,15);t&&$.fliegeZuPunkt(n,r),$d(gh(),e,rh.r0,{schliessen:_h,fliegen:()=>$.fliegeZuPunkt(n,r)})}function gh(){let e=q(`#rechts`);return e.classList.remove(`versteckt`),document.body.classList.remove(`rechts-zu`),e}function _h(){ih.panelGeschlossen(),Q.auswahl=-1,Q.auswahlToken++,$.waehle(-1),$.zeigeBahn(null),$.versteckeSystem(),Qm.setzeAuswahl(-1),q(`#rechts`).classList.add(`versteckt`),document.body.classList.add(`rechts-zu`),Su(`.zeile`).forEach(e=>e.classList.remove(`aktiv`))}var vh=q(`#tooltip`);function yh(e,t,n){vh.innerHTML=e,vh.classList.remove(`versteckt`);let r=vh.offsetWidth,i=vh.offsetHeight;vh.style.left=`${Math.min(t+16,innerWidth-r-8)}px`,vh.style.top=`${Math.min(n+16,innerHeight-i-8)}px`}$.onHover=(e,t,n)=>{let r=Q.ansicht?.feld;if(e<0||!r){vh.classList.add(`versteckt`);return}let i=Xl.filter(([,t])=>r.flags[e]&t).map(([e])=>`<span style="color:${Hl[e]}">● ${X(Q.konfig.detektoren[e].titel)}</span>`).join(`<br>`),a=r.dist[e]>=1e3?`${J(r.dist[e]/1e3,2)} kpc`:`${J(r.dist[e],1)} pc`;yh(`<b>${X(dh(e))}</b><br>
    <span class="mono">${a} · M<sub>G</sub> ${J(r.abs_g[e],1)} · BP−RP ${J(r.bp_rp[e],2)}</span>
    ${r.planeten[e]?`<br><span style="color:${Ul}">● ${K(r.planeten[e]>1?`tooltip.planeten`:`tooltip.planet`,{n:r.planeten[e]})}</span>`:``}
    ${i?`<br>`+i:``}${r.argus[e]&&Q.ebenen.has(`argus`)?`<br><span style="color:${Gl}">● ${K(`argus.gemeldet`)}</span>`:``}`,t,n)},$.onHoverPlanet=(e,t,n)=>{e&&yh(`<b>${X(e.pl_name)}</b><br><span class="mono">${J(e.pl_orbsmax,3)} ${K(`einheit.ae`)} · ${J(e.pl_orbper,1)} ${K(`einheit.tage`)} · ${J(e.pl_rade,1)} R⊕</span>`,t,n)},$.onHoverObjekt=(e,t,n)=>{if(!e)return;let r=e.distanz_pc>=1e3?`${J(e.distanz_pc/1e3,2)} kpc`:`${J(e.distanz_pc,0)} pc`;yh(`<b>${X(e.name)}</b><br><span class="mono">${X(Zd[e.typ]??e.typ)} · ${r}</span>`,t,n)},$.onKlick=e=>{if(!e)return;if(e.typ===`planet`){mh(e.planet);return}if(e.typ===`objekt`){hh(e.objekt,!1);return}let t=(Q.ansicht?.feld.planeten[e.index]??0)>0;fh(e.index,t)},$.renderer.domElement.addEventListener(`dblclick`,()=>{Q.auswahl>=0&&$.fliegeZu(Q.auswahl)}),$.onInteraktion=()=>{q(`#s-rotation`).checked&&(q(`#s-rotation`).checked=!1,$.setzeAutoRotation(!1))},$.onKameraRuhe=()=>{rh.kameraRuhe()},Qm.onWaehle=e=>fh(e,!0),Qm.onBereich=e=>{bh(e&&e.size?e:null),e?.size&&Cu(K(`meldung.hrBereich`,{n:Y(e.size)}))};function bh(e){Q.hervorgehoben=e,e||$.zeigeVerbindungen(null),q(`#hr-reset`).classList.toggle(`versteckt`,!e),Qm.setzeHervorhebung(e),uh()}q(`#hr-reset`).addEventListener(`click`,()=>{Qm.bereichLoeschen(),bh(null)}),q(`#hr-klein`).addEventListener(`click`,()=>{let e=q(`#hr-karte`).classList.toggle(`klein`);q(`#hr-klein`).textContent=e?`+`:`–`}),q(`#s-unzuverlaessig`).addEventListener(`change`,e=>{Q.unzuverlaessigAus=e.target.checked,uh()}),q(`#nur-markierte`).addEventListener(`change`,e=>{Q.nurMarkierte=e.target.checked,uh()}),q(`#farbmodus`).innerHTML=`<option value="stern">${K(`ebenen.sternfarbe`)}</option>`+Wu.map(e=>`<option value="${e.id}">${X(e.titel)}</option>`).join(``),q(`#groessenmodus`).innerHTML=`<option value="helligkeit">${K(`ebenen.groesseLeuchtkraft`)}</option><option value="gleich">${K(`ebenen.groesseGleich`)}</option>`+Wu.filter(e=>e.id!==`leuchtkraft`).map(e=>`<option value="${e.id}">${X(e.titel)}</option>`).join(``),q(`#farbmodus`).addEventListener(`change`,e=>{Q.farbmodus=e.target.value,Q.ansicht?$.setzeFarben(lh()):ad(Q.farbmodus,null)}),q(`#groessenmodus`).addEventListener(`change`,e=>{Q.groessenmodus=e.target.value,Q.ansicht&&$.setzeGroessen(Zu(Q.ansicht.feld,Q.groessenmodus))});var xh=!1;function Sh(e){xh=e,$.setzeFokus(e);let t=q(`#fokus-knopf`);t.classList.toggle(`aktiv`,e),t.setAttribute(`aria-pressed`,String(e))}q(`#fokus-knopf`).addEventListener(`click`,()=>Sh(!xh));function Ch(){let{quelle:e,zentrum:t}=rh.stand;return`${location.origin}${location.pathname}?${Fl({quelle:e,zentrum:t,sprache:uu,suche:Q.ansicht&&Q.auswahl>=0?Q.ansicht.feld.id.at(Q.auswahl):null,zeitmodus:Zm.modus,zeit:$.zeitJahre,reiter:Su(`[data-reiter]`).find(e=>e.classList.contains(`aktiv`))?.dataset.reiter??null,drehen:q(`#s-rotation`).checked})}`}async function wh(){let e=Ch();try{await navigator.clipboard.writeText(e),Cu(K(`werkzeug.linkKopiert`))}catch{Cu(K(`werkzeug.linkFehler`,{url:e}))}}q(`#link-knopf`).addEventListener(`click`,wh);var Th=new yf(q(`#buehne`),q(`#lasso-knopf`),e=>{let t=Q.ansicht;if(!t)return;let n=$.sterneIm((t,n)=>mf(t,n,e));n.length?(_h(),bh(new Set(n)),Sf(gh(),t.feld,n,{unzuverlaessigBit:16,titelVon:e=>({id:Xl[e][0],titel:Q.konfig?.detektoren[Xl[e][0]]?.titel??Xl[e][0]}),zurPruefliste:async e=>{try{let n=await xu.hinzufuegen(e,t.kandidatQuelle);Cu(K(n.vorhanden?`meldung.prueflisteNeuVorhanden`:`meldung.prueflisteNeu`,{neu:n.neu,vorhanden:n.vorhanden})),await ih.laden()}catch(e){Cu(e.message,!0)}},aufheben:()=>{bh(null),_h()}})):Cu(K(`meldung.lassoLeer`))});q(`#r-helligkeit`).addEventListener(`input`,e=>$.setzeHelligkeit(Number(e.target.value))),q(`#r-groesse`).addEventListener(`input`,e=>$.setzeGroesse(Number(e.target.value))),q(`#r-leuchten`).addEventListener(`input`,e=>$.setzeLeuchten(Number(e.target.value))),q(`#r-milchstrasse`).addEventListener(`input`,e=>$.setzeMilchstrasse(Number(e.target.value))),q(`#s-raster`).addEventListener(`change`,e=>$.setzeRaster(e.target.checked)),q(`#s-rotation`).addEventListener(`change`,e=>$.setzeAutoRotation(e.target.checked)),$.setzeGroesse(1.1),$.setzeAutoRotation(!0),ad(Q.farbmodus,null),q(`#suchfeld`).addEventListener(`keydown`,async e=>{if(e.key!==`Enter`||!Q.ansicht)return;let t=e.target,n=t.value.trim();if(n){t.disabled=!0;try{await Eh(n)}finally{t.disabled=!1,t.focus()}}});async function Eh(e){try{await rh.suche(e)}catch(e){Cu(e.message,!0)}}var Dh=q(`#hilfe`);q(`#hilfe-knopf`).addEventListener(`click`,()=>Dh.classList.remove(`versteckt`)),Dh.addEventListener(`click`,e=>{(e.target===Dh||e.target.dataset.schliessen!==void 0)&&Dh.classList.add(`versteckt`)}),document.addEventListener(`keydown`,e=>{let t=e.target.matches(`input:not([type=range]):not([type=checkbox]), select, textarea`);e.key===`Escape`?q(`#anmeldung`).classList.contains(`versteckt`)?Dh.classList.contains(`versteckt`)?Th.aktiv?Th.schalte(!1):xh?Sh(!1):t?e.target.blur():_h():Dh.classList.add(`versteckt`):q(`#anmeldung`).classList.add(`versteckt`):t||(e.key===`/`?(e.preventDefault(),q(`#suchfeld`).focus()):e.key===` `&&Q.ansicht?(e.preventDefault(),Zm.schalteUm()):e.key.toLowerCase()===`r`&&Q.ansicht?rh.startansicht():e.key.toLowerCase()===`h`?Dh.classList.toggle(`versteckt`):e.key.toLowerCase()===`l`&&Q.ansicht?Th.schalte(!Th.aktiv):e.key.toLowerCase()===`f`&&Q.ansicht?Sh(!xh):e.key.toLowerCase()===`c`&&!e.ctrlKey&&!e.metaKey&&Q.ansicht&&wh())}),If($,()=>rh.sgraPosition);async function Oh(){let e=q(`[data-zeitmodus="kosmisch"]`);try{let t=await fetch(Td);if(!t.ok)throw Error(`HTTP ${t.status}`);let n=rh.sonnenlage;if(n&&$.setzeKraftfeld(md(await t.arrayBuffer()),n))return;e.title=K(`zeit.grafikFehlt`)}catch(t){e.title=K(`zeit.feldFehlt`,{fehler:t.message})}e.setAttribute(`disabled`,``)}q(`#w-galaxis`).addEventListener(`click`,()=>oh()),q(`#w-demo`).addEventListener(`click`,()=>{rh.setzeQuelle(`demo`),oh()}),document.body.classList.add(`rechts-zu`,`modus-galaxis`,`ohne-daten`),(async()=>{try{Q.konfig=await gu.konfig()}catch(e){Cu(K(`meldung.serverWeg`,{fehler:e.message}),!0);return}q(`#zitierhinweis`).textContent=Q.konfig.zitierhinweis,await rh.init(Q.konfig.detektoren),await Oh(),sd(()=>{rh.statusAuffrischen()},Cu),await Promise.all([ih.init(),ah.init()]);let e=Pl(location.search);if(e){await kh(e);return}let t=null;try{t=localStorage.getItem(Xm)}catch{}t&&oh()})();async function kh(e){e.quelle&&rh.setzeQuelle(e.quelle),e.zentrum&&rh.setzeZentrum(e.zentrum),await oh(),e.zeitmodus&&Zm.setzeModus(e.zeitmodus),e.zeit&&Zm.setzeZeit(e.zeit),e.suche&&Q.ansicht&&await Eh(e.suche),e.ohnePanel&&_h(),e.reiter&&$m(e.reiter),e.drehen===!1&&(q(`#s-rotation`).checked=!1,$.setzeAutoRotation(!1))}