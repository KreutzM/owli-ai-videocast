import React from "react";
import {useCurrentFrame, useVideoConfig} from "remotion";
import type {TransformProductData} from "./types";

export const TransformProduct: React.FC<{product: TransformProductData; sceneStartMs: number}> = ({product, sceneStartMs}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const now = (frame + Math.ceil(sceneStartMs * fps / 1000)) * 1000 / fps - sceneStartMs;
  const active = product.highlights.find(beat => beat.startMs <= now && now < beat.endMs)?.factor;
  return <div style={{position:"absolute",left:"4%",top:"8%",width:"92%",color:"#DCEAF3",
    display:"flex",alignItems:"baseline",gap:15,fontSize:43,fontWeight:700,fontFamily:"DejaVu Sans, sans-serif"}}>
    <span>{product.left} =</span>
    {product.factors.map((factor, index) => <React.Fragment key={index}>
      {index > 0 && <span style={{color:"#89A6B7"}}>·</span>}
      <span style={{color:index === active ? product.accent : undefined,
        borderBottom:index === active ? "3px solid " + product.accent : "3px solid transparent",
        padding:"0 3px 4px",whiteSpace:"nowrap"}}>{factor}</span>
    </React.Fragment>)}
  </div>;
};
