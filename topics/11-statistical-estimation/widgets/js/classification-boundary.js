/** Interactive classification boundary with a real held-out evaluation set. */
import * as d3 from "../../../../static/lib/d3/d3.esm.js";
import { getPyodide } from "../../../../static/js/pyodide-manager.js";
import { installWidgetAccessibility } from "../../../../static/js/widget-a11y.js";

export async function initClassificationBoundaryVisualizer(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    container.innerHTML = `<div class="widget-loading-indicator">Loading classification tools...</div>`;

    let pyodide;
    try { pyodide = await getPyodide(["scikit-learn"]); }
    catch (error) {
        container.innerHTML = `<div class="widget-error" role="alert">The Python classification runtime could not be loaded.</div>`;
        return;
    }

    container.innerHTML = `
      <div class="widget-container">
        <div class="widget-canvas-container" style="width:100%;height:400px;cursor:crosshair;"></div>
        <div class="widget-controls" style="padding:15px;">
          <div class="control-grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;">
            <div><label class="widget-label" for="classifier-select">Classifier</label>
              <select id="classifier-select" class="widget-select"><option value="LogisticRegression">Logistic regression</option><option value="SVC">SVM (RBF kernel)</option></select></div>
            <div><label class="widget-label" for="svm-c-slider">Inverse regularization C: <span id="svm-c-val">1.00</span></label>
              <input type="range" id="svm-c-slider" min="-1" max="3" step="0.1" value="0" class="widget-slider"></div>
            <fieldset><legend class="widget-label">New training point class</legend>
              <label style="color:var(--color-primary);"><input type="radio" name="class-select" value="0" checked> Class 0</label>
              <label style="color:var(--color-accent);margin-left:10px;"><input type="radio" name="class-select" value="1"> Class 1</label></fieldset>
          </div>
          <div style="display:flex;gap:8px;margin-top:16px;flex-wrap:wrap;"><button id="reset-boundary-btn" class="widget-btn">Reset seeded train/test split</button><button id="clear-boundary-btn" class="widget-btn">Clear all points</button></div>
          <p class="widget-note">Filled points train the model. Hollow points are held out. Clicks add training points, so the validation score remains an independent check of the seeded sample.</p>
          <div class="widget-output" id="accuracy-display" aria-live="polite"></div>
        </div>
      </div>`;

    const classifierSelect=container.querySelector("#classifier-select");
    const cSlider=container.querySelector("#svm-c-slider");
    const cVal=container.querySelector("#svm-c-val");
    const output=container.querySelector("#accuracy-display");
    const resetBtn=container.querySelector("#reset-boundary-btn");
    const clearBtn=container.querySelector("#clear-boundary-btn");
    const plotContainer=container.querySelector(".widget-canvas-container");

    const seeded = () => [
      {x:-2.8,y:-1.8,class:0,role:"train"},{x:-2.2,y:-2.7,class:0,role:"train"},{x:-1.4,y:-1.5,class:0,role:"train"},{x:-1.0,y:-2.8,class:0,role:"train"},
      {x:2.8,y:1.8,class:1,role:"train"},{x:2.1,y:2.7,class:1,role:"train"},{x:1.3,y:1.4,class:1,role:"train"},{x:1.0,y:2.8,class:1,role:"train"},
      {x:-2.0,y:-1.0,class:0,role:"validation"},{x:-0.8,y:-1.6,class:0,role:"validation"},
      {x:2.0,y:1.0,class:1,role:"validation"},{x:0.8,y:1.6,class:1,role:"validation"},
    ];
    let points=seeded();

    const margin={top:20,right:20,bottom:42,left:45};
    const outerW=Math.max(360,plotContainer.clientWidth||640), outerH=400;
    const width=outerW-margin.left-margin.right, height=outerH-margin.top-margin.bottom;
    const root=d3.select(plotContainer).append("svg").attr("width","100%").attr("height","100%")
      .attr("viewBox",`0 0 ${outerW} ${outerH}`).attr("role","img")
      .attr("aria-label","Classifier decision boundary with filled training points and hollow held-out points");
    const svg=root.append("g").attr("transform",`translate(${margin.left},${margin.top})`);
    const x=d3.scaleLinear().domain([-5,5]).range([0,width]), y=d3.scaleLinear().domain([-5,5]).range([height,0]);
    svg.append("g").attr("transform",`translate(0,${height})`).call(d3.axisBottom(x)); svg.append("g").call(d3.axisLeft(y));
    const bg=svg.append("g"), pointLayer=svg.append("g");
    const colors=["var(--color-primary)","var(--color-accent)"];

    const pythonCode=`
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score
import numpy as np, json

def get_boundary(points_data, classifier_type, C, domain_x, domain_y, grid_size=60):
    train=[p for p in points_data if p.get('role','train') == 'train']
    valid=[p for p in points_data if p.get('role') == 'validation']
    if len(train) < 2: return None
    X=np.asarray([[p['x'],p['y']] for p in train],dtype=float); labels=np.asarray([p['class'] for p in train],dtype=int)
    if np.unique(labels).size < 2: return None
    if classifier_type == 'LogisticRegression':
        model=LogisticRegression(C=float(C),max_iter=5000,random_state=20260821)
    else:
        model=SVC(gamma='scale',C=float(C))
    model.fit(X,labels)
    train_acc=float(accuracy_score(labels,model.predict(X)))
    val_acc=None
    if valid:
        Xv=np.asarray([[p['x'],p['y']] for p in valid],dtype=float); yv=np.asarray([p['class'] for p in valid],dtype=int)
        val_acc=float(accuracy_score(yv,model.predict(Xv)))
    xx,yy=np.meshgrid(np.linspace(domain_x[0],domain_x[1],grid_size),np.linspace(domain_y[0],domain_y[1],grid_size))
    Z=model.decision_function(np.c_[xx.ravel(),yy.ravel()]).reshape(xx.shape)
    return json.dumps({'Z':Z.tolist(),'train_accuracy':train_acc,'validation_accuracy':val_acc})
`;
    await pyodide.runPythonAsync(pythonCode);
    const getBoundary=pyodide.globals.get("get_boundary");

    root.on("click",event=>{
      const [mx,my]=d3.pointer(event,svg.node()); if(mx<0||mx>width||my<0||my>height)return;
      const cls=+container.querySelector('input[name="class-select"]:checked').value;
      points.push({x:x.invert(mx),y:y.invert(my),class:cls,role:"train"}); drawPoints(); trainAndDraw();
    });

    function drawPoints(){
      pointLayer.selectAll("circle").data(points).join("circle").attr("cx",d=>x(d.x)).attr("cy",d=>y(d.y)).attr("r",6)
        .attr("fill",d=>d.role==="validation"?"var(--bg-surface-1)":colors[d.class]).attr("stroke",d=>colors[d.class])
        .attr("stroke-width",d=>d.role==="validation"?3:1.5);
    }

    async function trainAndDraw(){
      const C=10**(+cSlider.value); cVal.textContent=C.toFixed(2); output.textContent="Training...";
      const raw=await getBoundary(points,classifierSelect.value,C,x.domain(),y.domain());
      if(!raw){bg.selectAll("*").remove();output.textContent="Add training points from both classes.";return;}
      const result=JSON.parse(raw); const val=result.validation_accuracy;
      output.innerHTML=`<strong>Training accuracy:</strong> ${(100*result.train_accuracy).toFixed(1)}% · <strong>held-out accuracy:</strong> ${val==null?"not available":`${(100*val).toFixed(1)}%`}<br><span class="widget-note">A perfect training score can coexist with a worse held-out score; use the latter when comparing flexibility or C.</span>`;
      const grid=60,Z=result.Z.flat(),xd=x.domain(),yd=y.domain();
      const transform=d3.geoTransform({point(px,py){const xv=xd[0]+px/(grid-1)*(xd[1]-xd[0]);const yv=yd[0]+py/(grid-1)*(yd[1]-yd[0]);this.stream.point(x(xv),y(yv));}});
      const path=d3.geoPath(transform); bg.selectAll("*").remove();
      bg.selectAll(".decision-boundary").data(d3.contours().size([grid,grid]).thresholds([0])(Z)).join("path")
        .attr("class","decision-boundary").attr("d",path).attr("fill","none").attr("stroke","var(--text-primary)").attr("stroke-width",2).attr("stroke-dasharray","4,4");
      if(classifierSelect.value==="SVC") bg.selectAll(".margin").data(d3.contours().size([grid,grid]).thresholds([-1,1])(Z)).join("path")
        .attr("class","margin").attr("d",path).attr("fill","none").attr("stroke","var(--text-secondary)").attr("stroke-width",1).attr("stroke-dasharray","2,2");
    }

    classifierSelect.addEventListener("change",trainAndDraw); cSlider.addEventListener("input",trainAndDraw);
    resetBtn.addEventListener("click",()=>{points=seeded();drawPoints();trainAndDraw();});
    clearBtn.addEventListener("click",()=>{points=[];bg.selectAll("*").remove();output.textContent="";drawPoints();});
    installWidgetAccessibility(container,{keyboardPointerTarget:root.node()});
    drawPoints(); trainAndDraw();
}
