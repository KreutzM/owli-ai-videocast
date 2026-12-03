import React from "react";
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from "remotion";
import type {ReactNode} from "react";
import {MotionGeometry} from "./board-motion";
import {evaluateBoardMotion, normalState} from "./board-motion-math";
import type {MathBoardData, TransformProductData} from "./types";

type Point = number[];
const axes = ["#E36B64", "#42B58B", "#519AE0"];
const project = ([x,y,z]: Point): Point => [.85*x-.65*y, .36*x+.46*y-z];
const origin = (t: number[][]): Point => t.slice(0,3).map(row=>row[3]);
const tip = (t: number[][], i: number, length: number): Point =>
  origin(t).map((v,j)=>v+length*t[j][i]);

const formatCell = (v: number | string) => typeof v === "number"
  ? (Math.abs(v) < .0005 ? "0" : v.toFixed(3).replace(/\.?0+$/, "")).replace(".", ",").replace("-", "−") : v;

type BoardStep = MathBoardData["steps"][number];
type CellEmphasis = (row: number, column: number) => "pair" | "line" | undefined;

const Matrix: React.FC<{
  matrix: BoardStep["matrices"][number]; size: number; width: number; emphasis?: CellEmphasis; weight?: number;
}> = ({matrix,size,width,emphasis,weight=1}) => (
  <div style={{minWidth:0, textAlign:"center", flex:weight}}>
    <div style={{fontSize:32,color:"#68DCE5",marginBottom:15}}>{matrix.label}</div>
    <div style={{display:"inline-grid",width:"100%",gridTemplateColumns:"repeat("+matrix.rows[0].length+", minmax(0,1fr))",
      position:"relative",padding:"12px 16px",gap:"12px 16px",
      fontSize:size,fontVariantNumeric:"tabular-nums",maxWidth:"100%",boxSizing:"border-box"}}>
      {!matrix.headers&&[false,true].map(right=><div key={String(right)} style={{position:"absolute",top:0,bottom:0,width:12,
        [right?"right":"left"]:0,borderTop:"3px solid #A5B7C7",borderBottom:"3px solid #A5B7C7",
        [right?"borderRight":"borderLeft"]:"3px solid #A5B7C7"}}/>)}
      {matrix.headers?.map((v,i)=><span key={"h"+i} style={{color:"#68DCE5",borderBottom:"2px solid #31556a",fontWeight:700,fontSize:Math.min(size,28,Math.floor((width/matrix.rows[0].length-16)/Math.max(1,v.length*.68)))}}>{v}</span>)}
      {matrix.rows.flatMap((row,i)=>row.map((v,j)=>{
        const state = emphasis?.(i,j);
        const text = formatCell(v);
        return <span key={i+"-"+j} style={{
          whiteSpace:"nowrap",fontSize:Math.min(size,Math.floor((width/matrix.rows[0].length-16)/Math.max(1,text.length*.68))),
          ...(state && {background:state==="pair"?"#174957":"#102B3B", color:state==="pair"?"#68DCE5":undefined,
            borderRadius:5,boxShadow:state==="pair"?"inset 0 -3px #68DCE5":undefined}),
        }}>{text}</span>;
      }))}
    </div>
  </div>
);

const DotProduct: React.FC<{step: BoardStep; ms: number}> = ({step,ms}) => {
  const {row,column,termTimesMs} = step.dotProduct!;
  const [left,right] = step.matrices;
  const terms = left.rows[row].map((value,k) => {
    const operand = Number(right.rows[k][column]);
    return {value:Number(value), operand, product:Number(value)*operand};
  });
  const result = terms.reduce((sum,term)=>sum+term.product,0);
  const reveal = (start: number) => interpolate(ms,[start,start+450],[0,1],{
    extrapolateLeft:"clamp",extrapolateRight:"clamp",
  });
  return <div style={{marginBottom:15,color:"#F4F8FB",fontSize:28}}>
    <div style={{color:"#A5B7C7",marginBottom:8}}>
      Zeile {row+1} × Spalte {column+1}
    </div>
    <div style={{display:"flex",gap:12}}>
      {terms.map(({value,operand,product},k)=>{
        const progress = reveal(termTimesMs[k]);
        return <div key={k} style={{flex:1,minWidth:0,padding:"7px 10px",background:"#102B3B",
          opacity:progress,transform:`translateY(${12*(1-progress)}px)`,borderRadius:5}}>
          <div style={{fontSize:28}}>{formatCell(value)} · {operand<0?`(${formatCell(operand)})`:formatCell(operand)}</div>
          <div>{k===0?"":"+"}{product<0&&k>0?`(${formatCell(product)})`:formatCell(product)}</div>
        </div>;
      })}
      <div style={{display:"grid",alignItems:"center",fontWeight:700,color:"#68DCE5",
        opacity:reveal(termTimesMs[termTimesMs.length-1]+550),fontSize:38}}>
        {Math.abs(Number(result.toFixed(3))-result)<1e-10?"=":"≈"} {formatCell(result)}
      </div>
    </div>
  </div>;
};

export const MathBoard: React.FC<{board:MathBoardData; heading:string; sceneStartMs:number; cad?:ReactNode; product?:TransformProductData}> = ({board,heading,sceneStartMs,cad,product}) => {
  const frame=useCurrentFrame(), {fps}=useVideoConfig();
  const ms=(frame+Math.ceil(sceneStartMs*fps/1000))*1000/fps-sceneStartMs;
  const active=product?.highlights.find(beat=>beat.startMs<=ms&&ms<beat.endMs)?.factor;
  const step=board.steps.reduce((active,s)=>s.atMs<=ms?s:active,board.steps[0]);
  const dot = step.dotProduct;
  const pair = dot?.termTimesMs.reduce((active,time,index)=>time<=ms?index:active,-1) ?? -1;
  const emphasis = (index: number): CellEmphasis | undefined => dot && ((row,column)=>{
    if (index===0 && row===dot.row) return column===pair ? "pair" : "line";
    if (index===1 && column===dot.column) return row===pair ? "pair" : "line";
  });
  const motion=step.rotationMotion;
  const angle=motion ? motion.angleRad*Math.max(0,Math.min(1,(ms-step.atMs)/(motion.endMs-step.atMs))) : 0;
  const c=Math.cos(angle), sin=Math.sin(angle);
  const r=motion?.axis==="x"?[[1,0,0,0],[0,c,-sin,0],[0,sin,c,0],[0,0,0,1]]
    :motion?.axis==="y"?[[c,0,sin,0],[0,1,0,0],[-sin,0,c,0],[0,0,0,1]]
    :[[c,-sin,0,0],[sin,c,0,0],[0,0,1,0],[0,0,0,1]];
  const initialMatrices=motion?[...step.matrices,{label:motion.label,rows:r.map(row=>[0,1,2,3].map(j=>
    row.reduce((sum,v,i)=>sum+v*motion.base[i][j],0)))}]:step.matrices;
  const view = step.motionView;
  const animated = view && evaluateBoardMotion(view,step.atMs,ms);
  const comparison = step.comparisonView;
  const second = comparison && evaluateBoardMotion(comparison,step.atMs,ms);
  const pairViews = view?.type==="rigid"&&animated?.type==="rigid"
    &&comparison?.type==="rigid"&&second?.type==="rigid"
    ? [[view,animated],[comparison,second]] as const : null;
  const viewMatrices = view?.type==="rigid" && animated?.type==="rigid" ? [
    {label:view.matrixLabel, rows:view.rotationOnly ? animated.rows.slice(0,3).map(row=>row.slice(0,3)) : animated.rows},
    ...(view.probe && animated.output ? [
      {label:view.probe.inputLabel,rows:[...view.probe.vector,view.probe.w].map(v=>[v])},
      {label:view.probe.outputLabel,rows:[...animated.output.toArray(),view.probe.w].map(v=>[v])},
    ] : []),
  ] : [];
  const matrices = viewMatrices.length ? viewMatrices : initialMatrices;
  const valueUnit = view?.type === "rigid" && view.primitive.kind === "translate" ? " m" : "°";
  const displayValue = (value: number) => formatCell(valueUnit === "°" ? value * 180 / Math.PI : value) + valueUnit;
  const approaching = view?.type === "rigid" && animated?.type === "rigid" && animated.phase < 1
    && displayValue(animated.value) === displayValue(view.primitive.amount);
  const relation = approaching ? " ≈ " : " = ";
  const readout = view?.type === "rigid" && animated?.type === "rigid"
    ? (view.showTarget ? "Aktuell " : "") + view.valueLabel + relation + displayValue(animated.value)
      + (view.planarAngleLabel ? "   ·   " + view.planarAngleLabel + relation + displayValue(animated.planarAngle) : "")
    : null;
  const target = view?.type === "rigid" && view.showTarget
    ? "Ziel · " + view.valueLabel + " = " + displayValue(view.primitive.amount)
    : null;
  const solution = view?.type === "construction" && animated?.type === "construction"
    && animated.phase >= 1 && normalState(animated.feet, step.segments).orthogonal ? view.solutionDetail : undefined;
  const geometry=step.frames.length+step.segments.length>0;
  const split=Boolean(cad)||Boolean(geometry&&matrices.length);
  // Fixed camera and scale for the entire scene, rather than rescaling each beat.
  const all=board.steps.flatMap(s=>[
    ...s.frames.flatMap(f=>[origin(f.transform), ...[0,1,2].map(i=>tip(f.transform,i,.23))]),
    ...s.segments.flatMap(l=>[l.from,l.to]),
  ]).map(project);
  const x0=Math.min(0,...all.map(p=>p[0])),x1=Math.max(0,...all.map(p=>p[0]));
  const y0=Math.min(0,...all.map(p=>p[1])),y1=Math.max(0,...all.map(p=>p[1]));
  const scale=Math.min(400,620/Math.max(.5,x1-x0),350/Math.max(.5,y1-y0));
  const xy=(p:Point)=>{const [x,y]=project(p);return [380+(x-(x0+x1)/2)*scale,245+(y-(y0+y1)/2)*scale];};
  const line=(a:Point,b:Point,color:string,width:number,dashed=false)=><line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={color} strokeWidth={width} strokeLinecap="round" strokeDasharray={dashed?"8 6":undefined}/>;
  type Label = {text:string; anchor:Point; color:string; priority:number};
  const candidates: Label[] = [
    ...step.frames.map(f=>({text:f.label,anchor:xy(origin(f.transform)),color:"#F4F8FB",priority:0})),
    ...step.segments.filter(l=>l.label).map(l=>({text:l.label!,anchor:xy(l.from.map((v,i)=>(v+l.to[i])/2)),color:l.color,priority:1})),
    ...step.frames.flatMap(f=>[0,1,2].map(j=>({text:["x","y","z"][j],anchor:xy(tip(f.transform,j,.23)),color:axes[j],priority:2}))),
  ];
  const merged: Label[]=[];
  for(const label of candidates){
    const same=merged.find(l=>l.priority===label.priority&&l.color===label.color&&Math.hypot(l.anchor[0]-label.anchor[0],l.anchor[1]-label.anchor[1])<7);
    if(same){if(!same.text.split(" / ").includes(label.text))same.text+=" / "+label.text;}
    else merged.push({...label});
  }
  const placed: (Label & {x:number;y:number;w:number})[]=[];
  for(const label of merged.sort((a,b)=>a.priority-b.priority)){
    const w= Math.max(22,label.text.length*13+12);
    const [ax,ay]=label.anchor;
    const offsets:Point[]=[[0,-25],[0,30],[45,-25],[-45,-25],[45,30],[-45,30]];
    for(let radius=60;radius<=360;radius+=30) for(let j=0;j<12;j++)
      offsets.push([radius*Math.cos(j*Math.PI/6),radius*Math.sin(j*Math.PI/6)]);
    const fits=(x:number,y:number)=>x-w/2>=8&&x+w/2<=752&&y>=14&&y<=476&&
      placed.every(p=>Math.abs(p.x-x)>(p.w+w)/2+5||Math.abs(p.y-y)>28);
    const offset=offsets.find(([dx,dy])=>fits(ax+dx,ay+dy));
    if(offset)placed.push({...label,x:ax+offset[0],y:ay+offset[1],w});
    else if(label.priority<2)throw new Error("Cannot place mandatory math board label: "+label.text);
  }
  const cadSize=board.cadPanel??{width:760,height:490};
  const size=dot&&!geometry&&!cad?53:(geometry||cad)?(matrices.length>1?30:37):(matrices.length>1?37:48);
  return <AbsoluteFill style={{background:"#081A2A",color:"#F4F8FB",fontFamily:"DejaVu Sans, sans-serif",padding:"42px 72px",boxSizing:"border-box"}}>
    <div style={{fontSize:45,fontWeight:700,color:"#68DCE5"}}>{heading}</div>
    <div style={{fontSize:37,marginTop:16,fontWeight:600}}>{step.title}{readout&&!pairViews&&<span style={{color:"#D99239"}}> · {readout}</span>}{motion&&<span style={{color:"#68DCE5"}}> · {formatCell(angle*180/Math.PI)}°</span>}</div>
    {product&&<div style={{fontSize:35,marginTop:10,display:"flex",gap:12}}><span>{product.left} =</span>{product.factors.map((factor,i)=><span key={i} style={{color:i===active?product.accent:undefined,textDecoration:i===active?"underline":undefined,textUnderlineOffset:6}}>{i?"· ":""}{factor}</span>)}</div>}
    <div style={{display:"flex",alignItems:"center",gap:28,flex:1,minHeight:0}}>
      {pairViews?.map(([visual,state],i)=>{
        const coordinate = state.output?.toArray() ?? state.rows.slice(0,3).map(row=>row[3]);
        return <div key={i} style={{width:"calc(50% - 14px)",textAlign:"center"}}>
          <div style={{fontSize:35,marginBottom:12,color:"#68DCE5"}}>{visual.matrixLabel}</div>
          <MotionGeometry view={visual} motion={state} segments={step.segments} format={formatCell} width="100%"/>
          <div style={{fontSize:30,marginTop:12}}>{visual.probe?.outputLabel??"O"} = ({coordinate.map(formatCell).join("; ")}) m</div>
        </div>;
      })}
      {!pairViews&&(cad?<div style={{position:"relative",width:cadSize.width,height:cadSize.height,flexShrink:0}}>{cad}</div>:view&&animated?<MotionGeometry view={view} motion={animated} segments={step.segments} format={formatCell}/>:(geometry||split)&&<svg viewBox="0 0 760 490" style={{width:split||step.matrices.length?"43%":"100%",maxHeight:"100%",flexShrink:0}}>
        {step.segments.map((l,i)=>{const a=xy(l.from),b=xy(l.to);return <g key={i}>
          {line(a,b,l.color,5,i===0&&l.label==="z vorher")}
          {l.label?.startsWith("a")&&<>{[a,b].map((p,j)=><circle key={j} cx={p[0]} cy={p[1]} r="6" fill={l.color}/>)}</>}
        </g>;})}
        {step.frames.map((f,i)=>{const a=xy(origin(f.transform));return <g key={f.label}>
          {[0,1,2].map(j=>{const b=xy(tip(f.transform,j,.23));return <g key={j}>
          {line(a,b,axes[j],5,i===0&&step.frames.length>1)}
          <circle cx={b[0]} cy={b[1]} r="4" fill={axes[j]}/></g>;})}
          <circle cx={a[0]} cy={a[1]} r="5" fill="#F4F8FB"/>
        </g>;})}
        {placed.map((p,i)=><g key={i}>
          <line x1={p.anchor[0]} y1={p.anchor[1]} x2={p.x} y2={p.y} stroke={p.color} strokeWidth="1.2" strokeOpacity=".7"/>
          <rect x={p.x-p.w/2} y={p.y-13} width={p.w} height="26" rx="4" fill="#081A2A" stroke={p.color} strokeOpacity=".5"/>
          <text x={p.x} y={p.y+6} fill={p.color} fontSize="19" textAnchor="middle">{p.text}</text>
        </g>)}
      </svg>)}
      {step.notes&&<ol style={{listStyle:"none",margin:0,padding:"0 16px",flex:1,fontSize:38}}>
        {step.notes.map(note=><li key={note} style={{padding:"20px 24px",margin:"16px 0",borderLeft:"4px solid #68DCE5",
          background:"#102B3B",borderRadius:6}}>{note}</li>)}
      </ol>}
      {!pairViews&&matrices.length>0&&<div style={{display:"flex",flex:1,minWidth:0,gap:16,alignItems:"center"}}>
        {matrices.map((matrix,i)=><React.Fragment key={i}>
          {(dot&&i===1 || view?.type==="rigid"&&view.probe&&!view.probe.fixed&&i>0)
            &&<span style={{fontSize:35,color:"#A5B7C7",flexShrink:0}}>{i===1?"×":"="}</span>}
          <Matrix matrix={matrix} size={view?43:size}
            width={view?.type==="rigid"&&view.probe ? (i===0?465:155)
              :(cad?1748-cadSize.width:view?848:geometry||split?970:1776)/matrices.length-(dot?44:24)}
            weight={view?.type==="rigid"&&view.probe&&i===0?2.8:dot&&matrix.rows[0].length>1?2.5:1}
            emphasis={view?.type==="rigid" && view.probe && i>0 ? (row)=>row===3?"pair":undefined
              :view?.type==="rigid" && view.focusCell && i===0
                ? (row,column)=>view.focusCell?.[0]===row&&view.focusCell[1]===column?"pair":undefined
                :step.cellHighlights?.length ? (row,column)=>step.cellHighlights?.some(h=>
                  h.matrix===i&&(h.row===undefined||h.row===row)&&(h.column===undefined||h.column===column))?"pair":undefined
                  :emphasis(i)}/>
        </React.Fragment>)}
      </div>}
    </div>
    {dot&&<DotProduct step={step} ms={ms}/>}
    <div style={{fontSize:32,lineHeight:1.25,borderTop:"2px solid #31556a",paddingTop:20,minHeight:80}}>
      {solution ?? step.detail}
      {solution && <span style={{color:"#68DCE5",marginLeft:26}}>n · zᵢ₋₁ = 0   und   n · zᵢ = 0</span>}
      {target && <span style={{color:"#A5B7C7",marginLeft:26}}>{target}</span>}
    </div>
  </AbsoluteFill>;
};
