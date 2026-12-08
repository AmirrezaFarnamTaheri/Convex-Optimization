/** Robust line fitting: least squares, Huber IRLS, and deterministic consensus fit. */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import {
    createManagedResizeObserver,
    installWidgetAccessibility,
    motionDuration,
} from "../../../../static/js/widget-a11y.js";

export function initRobustRegression(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
        <div class="robust-regression-widget">
            <div class="widget-canvas-container" style="width:100%;height:400px;"></div>
            <div class="widget-controls" style="padding:15px;">
                <p class="widget-instructions">Click the plot to add observations. Add one or two distant outliers and compare how each estimator moves.</p>
                <div style="display:flex;gap:12px;align-items:end;flex-wrap:wrap;">
                    <button id="clear-rr-btn">Reset baseline data</button>
                    <div id="huber-delta-control">
                        <label for="huber-delta-slider">Huber delta: <span id="huber-delta-val">1.0</span></label>
                        <input type="range" id="huber-delta-slider" min="0.1" max="3" step="0.1" value="1">
                    </div>
                    <div>
                        <label for="consensus-threshold-slider">Consensus residual threshold: <span id="consensus-threshold-val">0.8</span></label>
                        <input type="range" id="consensus-threshold-slider" min="0.2" max="2" step="0.1" value="0.8">
                    </div>
                </div>
                <div class="legend" style="margin-top:10px;">
                    <span style="color:var(--color-danger);font-weight:bold;">―</span> Least squares
                    <span style="color:var(--color-success);margin-left:10px;font-weight:bold;">―</span> Huber IRLS
                    <span style="color:var(--color-accent);margin-left:10px;font-weight:bold;">―</span> Deterministic consensus fit
                </div>
                <div id="residuals-display" class="widget-output" aria-live="polite"></div>
            </div>
        </div>`;

    const clearBtn = container.querySelector("#clear-rr-btn");
    const huberDeltaSlider = container.querySelector("#huber-delta-slider");
    const huberDeltaVal = container.querySelector("#huber-delta-val");
    const consensusSlider = container.querySelector("#consensus-threshold-slider");
    const consensusVal = container.querySelector("#consensus-threshold-val");
    const residualsDisplay = container.querySelector("#residuals-display");
    const plotContainer = container.querySelector(".widget-canvas-container");

    const baseline = [
        {x:-3,y:-2.5},{x:-2,y:-1.5},{x:-1,y:-0.5},
        {x:0,y:0.5},{x:1,y:1.5},{x:2,y:2.5},
    ];
    let points = baseline.map(d=>({...d}));
    let svg, x, y, overlay;

    function leastSquares(data) {
        if (data.length < 2) return null;
        const n=data.length;
        const meanX=d3.mean(data,d=>d.x), meanY=d3.mean(data,d=>d.y);
        const sxx=d3.sum(data,d=>(d.x-meanX)**2);
        if (sxx < 1e-12) return null;
        const sxy=d3.sum(data,d=>(d.x-meanX)*(d.y-meanY));
        const m=sxy/sxx;
        return {m,b:meanY-m*meanX};
    }

    function weightedLeastSquares(data, weights) {
        const sw=d3.sum(weights);
        if (sw <= 1e-12) return null;
        const mx=d3.sum(data,(d,i)=>weights[i]*d.x)/sw;
        const my=d3.sum(data,(d,i)=>weights[i]*d.y)/sw;
        const sxx=d3.sum(data,(d,i)=>weights[i]*(d.x-mx)**2);
        if (sxx < 1e-12) return null;
        const sxy=d3.sum(data,(d,i)=>weights[i]*(d.x-mx)*(d.y-my));
        const m=sxy/sxx;
        return {m,b:my-m*mx};
    }

    function huberRegression(data, delta=1, maxIter=100, tol=1e-8) {
        let model=leastSquares(data);
        if (!model) return null;
        for (let iter=0;iter<maxIter;iter++) {
            const weights=data.map(d=>{
                const r=Math.abs(d.y-(model.m*d.x+model.b));
                return r <= delta ? 1 : delta/Math.max(r,1e-12);
            });
            const next=weightedLeastSquares(data,weights);
            if (!next) break;
            const change=Math.hypot(next.m-model.m,next.b-model.b);
            model=next;
            if (change<tol) break;
        }
        return model;
    }

    function deterministicConsensus(data, threshold=0.8) {
        if (data.length<2) return null;
        let best=null;
        for (let i=0;i<data.length;i++) for (let j=i+1;j<data.length;j++) {
            if (Math.abs(data[i].x-data[j].x)<1e-12) continue;
            const m=(data[j].y-data[i].y)/(data[j].x-data[i].x);
            const b=data[i].y-m*data[i].x;
            const residuals=data.map(p=>Math.abs(p.y-(m*p.x+b)));
            const inliers=data.filter((_,k)=>residuals[k]<=threshold);
            if (inliers.length<2) continue;
            const sorted=residuals.slice().sort((a,b)=>a-b);
            const median=sorted[Math.floor(sorted.length/2)];
            if (!best || inliers.length>best.inliers.length || (inliers.length===best.inliers.length && median<best.median)) {
                best={inliers,median};
            }
        }
        return best ? leastSquares(best.inliers) : leastSquares(data);
    }

    function metrics(data, model, delta) {
        if (!model || !data.length) return null;
        const residuals=data.map(p=>p.y-(model.m*p.x+model.b));
        const abs=residuals.map(Math.abs).sort((a,b)=>a-b);
        const mse=d3.mean(residuals,r=>r*r);
        const med=abs[Math.floor(abs.length/2)];
        const inlierResiduals=residuals.filter(r=>Math.abs(r)<=delta);
        const inlierRmse=inlierResiduals.length ? Math.sqrt(d3.mean(inlierResiduals,r=>r*r)) : NaN;
        return {mse,med,inlierRmse,inliers:inlierResiduals.length};
    }

    function setupChart() {
        plotContainer.innerHTML="";
        const margin={top:20,right:20,bottom:42,left:50};
        const outerW=Math.max(360,plotContainer.clientWidth||640);
        const outerH=Math.max(300,plotContainer.clientHeight||400);
        const width=outerW-margin.left-margin.right, height=outerH-margin.top-margin.bottom;
        svg=d3.select(plotContainer).append("svg").attr("width","100%").attr("height","100%")
            .attr("viewBox",`0 0 ${outerW} ${outerH}`).attr("role","img")
            .attr("aria-label","Robust regression comparison with least squares, Huber IRLS, and deterministic consensus fit")
            .append("g").attr("transform",`translate(${margin.left},${margin.top})`);
        x=d3.scaleLinear().domain([-5,5]).range([0,width]);
        y=d3.scaleLinear().domain([-5,5]).range([height,0]);
        svg.append("g").attr("transform",`translate(0,${height})`).call(d3.axisBottom(x));
        svg.append("g").call(d3.axisLeft(y));
        svg.append("g").attr("class","points-group");
        for (const [cls,color] of [["ls-line","var(--color-danger)"],["huber-line","var(--color-success)"],["consensus-line","var(--color-accent)"]]) {
            svg.append("path").attr("class",cls).attr("stroke",color).attr("stroke-width",2.5).attr("fill","none");
        }
        overlay=svg.append("rect").attr("width",width).attr("height",height).style("fill","none").style("pointer-events","all")
            .on("click",event=>{ const [mx,my]=d3.pointer(event,svg.node()); points.push({x:x.invert(mx),y:y.invert(my)}); update(); });
        installWidgetAccessibility(container,{keyboardPointerTarget:overlay.node()});
        update();
    }

    function drawLine(selector, model) {
        const line=d3.line().x(d=>x(d[0])).y(d=>y(d[1]));
        const values=model ? [[-5,model.m*(-5)+model.b],[5,model.m*5+model.b]] : [];
        svg.select(selector).datum(values).transition().duration(motionDuration(160)).attr("d",values.length?line:null);
    }

    function update() {
        if (!svg) return;
        const delta=+huberDeltaSlider.value, threshold=+consensusSlider.value;
        huberDeltaVal.textContent=delta.toFixed(1);
        consensusVal.textContent=threshold.toFixed(1);
        svg.select(".points-group").selectAll("circle").data(points).join("circle")
            .attr("cx",d=>x(d.x)).attr("cy",d=>y(d.y)).attr("r",5).attr("fill","var(--color-primary)");
        const models={LS:leastSquares(points),Huber:huberRegression(points,delta),Consensus:deterministicConsensus(points,threshold)};
        drawLine(".ls-line",models.LS); drawLine(".huber-line",models.Huber); drawLine(".consensus-line",models.Consensus);
        if (points.length<2 || !models.LS) { residualsDisplay.textContent="Add at least two points with distinct x-coordinates."; return; }
        const rows=Object.entries(models).map(([name,model])=>{
            const m=metrics(points,model,threshold);
            return `<tr><th scope="row">${name}</th><td>${m.mse.toFixed(3)}</td><td>${m.med.toFixed(3)}</td><td>${Number.isFinite(m.inlierRmse)?m.inlierRmse.toFixed(3):"–"}</td><td>${m.inliers}/${points.length}</td></tr>`;
        }).join("");
        residualsDisplay.innerHTML=`<table class="metric-table"><caption>Residual diagnostics on the displayed observations</caption><thead><tr><th>Estimator</th><th>MSE</th><th>Median |r|</th><th>Inlier RMSE</th><th>Within threshold</th></tr></thead><tbody>${rows}</tbody></table><p>Huber uses delta=${delta.toFixed(1)}. The consensus fit checks every point pair, so repeated runs on the same data are identical.</p>`;
    }

    clearBtn.addEventListener("click",()=>{ points=baseline.map(d=>({...d})); update(); });
    huberDeltaSlider.addEventListener("input",update);
    consensusSlider.addEventListener("input",update);
    createManagedResizeObserver(()=>setupChart()).observe(plotContainer);
    setupChart();
}
