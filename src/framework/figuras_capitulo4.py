"""Gera G1-G9 em PNG a 300 dpi e 16 cm de largura, sem títulos internos."""
import os
import textwrap
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/jana-matplotlib")
os.environ.setdefault("XDG_CACHE_HOME", "/private/tmp/jana-cache")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import Rectangle
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "resultados" / "framework" / "figuras"
WIDTH = 16 / 2.54
COLORS = ["#17365D", "#4472C4", "#9DC3E6", "#806000", "#BF9000",
          "#548235", "#A9D18E", "#7030A0", "#7F7F7F"]
HATCHES = ["", "//", "\\\\", "..", "xx", "++", "oo", "--", "**"]
CLASSES = {"A":"#1f4e79", "B":"#8faadc", "C":"#e2e2e2"}
plt.rcParams.update({"font.family":["Arial","Helvetica","DejaVu Sans"],"font.size":10,
    "axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":0.65,
    "figure.facecolor":"white","axes.facecolor":"white","savefig.facecolor":"white",
    "hatch.linewidth":0.55})


def br(x, digits=1):
    return f"{x:,.{digits}f}".replace(",","X").replace(".",",").replace("X",".")


def formatter(digits=1):
    return FuncFormatter(lambda x, _: br(x,digits))


def wrap(s, width=28):
    return "\n".join(textwrap.wrap(s,width=width,break_long_words=False,break_on_hyphens=False))


def save(fig, name):
    OUT.mkdir(parents=True,exist_ok=True)
    fig.savefig(OUT/f"{name}.png",dpi=300)
    fig.savefig(OUT/f"{name}.pdf")
    plt.close(fig)


def g1(R):
    fig, ax = plt.subplots(figsize=(WIDTH,3.5),layout="constrained")
    ranking=R["abc_ranking"]
    xs=np.arange(1,len(ranking)+1)
    vals=[v for _,v in ranking]
    cls=[R["class_abc"][f] for f,_ in ranking]
    ax.bar(xs,vals,width=.86,color=[CLASSES[c] for c in cls],edgecolor="#555",linewidth=.2)
    ax.set_xlabel("Famílias em ordem decrescente de faturamento (posição)")
    ax.set_ylabel("Faturamento (R$)")
    ax.yaxis.set_major_formatter(formatter(0))
    ax.set_xlim(.3,len(ranking)+.7)
    ax2=ax.twinx()
    ax2.spines["right"].set_visible(True)
    cum=[R["cumulative_abc"][f] for f,_ in ranking]
    ax2.plot(xs,cum,color="black",linewidth=1.15)
    ax2.set_ylim(0,100)
    ax2.set_ylabel("Faturamento acumulado (%)")
    ax2.yaxis.set_major_formatter(formatter(0))
    nA,nB=R["abc_class_totals"]["A"]["families"],R["abc_class_totals"]["B"]["families"]
    for x in (nA+.5,nA+nB+.5): ax.axvline(x,color="#333",linestyle="--",linewidth=.8)
    for label,x in (("Classe A",nA/2),("Classe B",nA+nB/2),("Classe C",nA+nB+(len(ranking)-nA-nB)/2)):
        ax.text(x,ax.get_ylim()[1]*.91,label,ha="center",fontsize=10,fontweight="bold")
    save(fig,"G1_curva_abc")


def g2(R):
    rules=R["rules"]
    fig,ax=plt.subplots(figsize=(WIDTH,3.7),layout="constrained")
    sc=ax.scatter([100*r["suporte"] for r in rules],[100*r["confianca"] for r in rules],
        c=[r["lift"] for r in rules],s=[28+28*(r["lift"]-1) for r in rules],cmap="cividis",
        edgecolor="black",linewidth=.45)
    cb=fig.colorbar(sc,ax=ax,pad=.015)
    cb.set_label("Lift")
    cb.ax.yaxis.set_major_formatter(formatter(2))
    targets=[("CR-39","1.59"),("Incolor","1.59"),("1.60","ULTRAVEX"),("1.74","BIFOCAL")]
    target_labels=["CR-39 e índice 1,59","Incolor e índice 1,59","Índice 1,60 e ULTRAVEX","Índice 1,74 e bifocal"]
    for target,label,offset in zip(targets,target_labels,[(-8,23),(24,-23),(-118,24),(38,-34)]):
        target_items={f"Material={target[0]}",f"Indice={target[1]}"} if target[0]!="1.74" else {"Indice=1.74","Tipo=BIFOCAL"}
        if target[0]=="Incolor": target_items={"Revestimento=Incolor","Indice=1.59"}
        if target[0]=="1.60": target_items={"Indice=1.60","Material=ULTRAVEX"}
        matched=[r for r in rules if set(r["antecedente"]+r["consequente"])==target_items]
        if matched:
            r=max(matched,key=lambda x:x["confianca"])
            ax.annotate(label,(100*r["suporte"],100*r["confianca"]),xytext=offset,textcoords="offset points",
                        fontsize=10,arrowprops={"arrowstyle":"-","linewidth":.5})
    ax.set_xlabel("Suporte (%)")
    ax.set_ylabel("Confiança (%)")
    ax.xaxis.set_major_formatter(formatter(1));ax.yaxis.set_major_formatter(formatter(1))
    save(fig,"G2_dispersao_regras")


def g3(R):
    fig,ax=plt.subplots(figsize=(WIDTH,5.2),layout="constrained")
    markers={"Alto volume e alta margem":("o","#17365D"),"Baixo volume e alta margem":("s","#8FAADC"),
             "Alto volume e baixa margem":("^","#806000"),"Baixo volume e baixa margem":("D","#7F7F7F")}
    for quad,(marker,color) in markers.items():
        names=[f for f in R["all_families"] if R["quadrants"][f]==quad]
        ax.scatter([R["family_stats"][f]["qtd"] for f in names],
                   [R["family_stats"][f]["marg_pct"] for f in names],
                   marker=marker,s=22,color=color,edgecolor="black",linewidth=.35,alpha=.9,
                   label=f"{quad} ({len(names)})")
    ax.axvline(R["median_volume"],color="#333",linestyle="--",linewidth=.8)
    ax.axhline(R["median_margin_pct"],color="#333",linestyle="--",linewidth=.8)
    ax.axhline(0,color="black",linewidth=1)
    ax.set_xlabel("Volume vendido (unidades)")
    ax.set_ylabel("Margem bruta (%)")
    ax.xaxis.set_major_formatter(formatter(0));ax.yaxis.set_major_formatter(formatter(0))
    ax.legend(loc="upper center",bbox_to_anchor=(.5,-.19),ncol=2,frameon=False,fontsize=10)
    save(fig,"G3_matriz_bcg_adaptada")


def g4(R):
    types=["MONOFOCAL","BIFOCAL","PROGRESSIVA","OCUPACIONAL"]
    mats=["CR-39","POLI","ULTRAVEX","Trivex","High-Index"]
    values=np.full((4,5),np.nan);ns=np.zeros((4,5),dtype=int)
    for i,t in enumerate(types):
        for j,m in enumerate(mats):
            a=R["type_material"].get((t,m))
            if a:
                values[i,j]=a["margin_pct"];ns[i,j]=a["n"]
    masked=np.ma.masked_invalid(values)
    fig,ax=plt.subplots(figsize=(WIDTH,3.9),layout="constrained")
    cm=plt.get_cmap("cividis").copy();cm.set_bad("#eeeeee")
    im=ax.imshow(masked,cmap=cm,aspect="auto")
    for i in range(4):
        for j in range(5):
            if np.isfinite(values[i,j]):
                text_color="white" if values[i,j] < (np.nanmin(values)+np.nanmax(values))/2 else "black"
                ax.text(j,i,f"{br(values[i,j],1)}%\nn = {ns[i,j]}",ha="center",va="center",fontsize=10,color=text_color)
            else:
                ax.text(j,i,"sem\nregistro",ha="center",va="center",fontsize=10,color="#444")
            if ns[i,j]<3:
                ax.add_patch(Rectangle((j-.5,i-.5),1,1,fill=False,hatch="///",edgecolor="#777",linewidth=.2))
    ax.set_xticks(range(5),mats);ax.set_yticks(range(4),[x.capitalize() for x in types])
    ax.set_xlabel("Material");ax.set_ylabel("Tipo de lente")
    for spine in ax.spines.values():spine.set_visible(False)
    cb=fig.colorbar(im,ax=ax,pad=.02);cb.set_label("Margem média (%)");cb.ax.yaxis.set_major_formatter(formatter(0))
    save(fig,"G4_mapa_calor_margem_tipo_material")


def g5(R):
    s=R["scenarios"]["S0"];fam=R["families"]
    fig,axes=plt.subplots(1,2,figsize=(WIDTH,15.0),layout="constrained")
    for ax,label,Rv,Cv,color in [(axes[0],"Rede positiva",s["Rpos"],s["Cpos"],"#17365D"),
                                  (axes[1],"Rede negativa",s["Rneg"],s["Cneg"],"#806000")]:
        rc=Rv+Cv;idx=np.argsort(rc)[-15:]
        ax.barh(range(15),rc[idx],color=color,edgecolor="black",linewidth=.35,height=.74)
        ax.set_yticks(range(15),[wrap(fam[i],18) for i in idx],fontsize=10)
        ax.set_xlabel(f"Proeminência (R + C) — {label}")
        ax.xaxis.set_major_formatter(formatter(1))
    save(fig,"G5_proeminencia_redes")


def g6(R):
    s=R["scenarios"]["S0"];fam=R["families"]
    idx=np.argsort(-s["F"],kind="mergesort")[:20][::-1]
    contrib=s["E"]*s["w"]
    fig,ax=plt.subplots(figsize=(WIDTH,16.0))
    left=np.zeros(20)
    for j,label in enumerate(["Faturamento","Margem","Volume","Interdependência positiva","Interdependência negativa",
                              "Fornecedor","Personalização","Exigência técnica","Disponibilidade"]):
        vals=contrib[idx,j]
        ax.barh(range(20),vals,left=left,color=COLORS[j],hatch=HATCHES[j],edgecolor="#333",linewidth=.25,
                height=.74,label=label)
        left+=vals
    ax.set_yticks(range(20),[f"{20-k}. {wrap(fam[i],25)}" for k,i in enumerate(idx)],fontsize=10)
    for k,i in enumerate(idx):ax.text(left[k]+.035,k,br(s["F"][i],3),va="center",fontsize=10)
    ax.set_xlabel("Contribuição para a nota final F (peso global × nota)")
    ax.xaxis.set_major_formatter(formatter(1));ax.set_xlim(0,float(left.max())*1.12)
    ax.legend(loc="upper center",bbox_to_anchor=(.5,-.095),ncol=3,frameon=False,fontsize=9.5)
    fig.subplots_adjust(bottom=.14)
    save(fig,"G6_ranking_wsm_contribuicoes")


def g7(R):
    fam=R["families"];n=len(fam);x=np.array([R["positions_abc_a"][f] for f in fam]);y=np.array([R["positions_wsm"][f] for f in fam])
    movement=R["movement"]
    rises=list(np.argsort(-movement)[:5]);falls=list(np.argsort(movement)[:5])
    fig,ax=plt.subplots(figsize=(WIDTH,5.8),layout="constrained")
    ax.scatter(x,y,s=18,color="#B7B7B7",edgecolor="#333",linewidth=.35)
    ax.plot([1,n],[1,n],linestyle="--",color="black",linewidth=.85)
    labels={i:f"↑{k+1}" for k,i in enumerate(rises)}
    labels.update({i:f"↓{k+1}" for k,i in enumerate(falls)})
    for k,i in enumerate(rises+falls):
        ax.scatter(x[i],y[i],s=31,marker="o" if i in rises else "s",color="#17365D" if i in rises else "#806000",
                   edgecolor="black",linewidth=.45,zorder=3)
        dx=5 if k%2==0 else -5; dy=8 if (k//2)%2==0 else -9
        ax.annotate(labels[i],(x[i],y[i]),xytext=(dx,dy),textcoords="offset points",fontsize=10,fontweight="bold",
                    ha="left" if dx>0 else "right",arrowprops={"arrowstyle":"-","linewidth":.35,"color":"#555"})
    ax.set_xlabel("Posição no ranking ABC (1 a 83)");ax.set_ylabel("Posição no ranking WSM (1 a 83)")
    ax.set_xlim(0,n+2);ax.set_ylim(n+2,0);ax.xaxis.set_major_formatter(formatter(0));ax.yaxis.set_major_formatter(formatter(0))
    save(fig,"G7_posicao_abc_wsm")


def g8(R):
    fam=R["families"];m=R["movement"]
    rises=list(np.argsort(-m)[:10]);falls=list(np.argsort(m)[:10])
    order=sorted(rises+falls,key=lambda i:m[i])
    fig,ax=plt.subplots(figsize=(WIDTH,14.0),layout="constrained")
    bars=ax.barh(range(20),[m[i] for i in order],height=.74,
        color=["#17365D" if m[i]>0 else "#806000" if m[i]<0 else "#7F7F7F" for i in order],
        edgecolor="black",linewidth=.35)
    for bar,i in zip(bars,order):bar.set_hatch("//" if m[i]<0 else "")
    ax.axvline(0,color="black",linewidth=.8)
    ax.set_yticks(range(20),[wrap(fam[i],27) for i in order],fontsize=10)
    for row,i in enumerate(order):
        ax.text(m[i]+(1 if m[i]>=0 else -1),row,br(abs(m[i]),0),ha="left" if m[i]>=0 else "right",va="center",fontsize=10)
    ax.set_xlabel("Posições ganhas (+) ou perdidas (−) do ABC para o WSM")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:br(x,0).replace("-","−")))
    ax.set_xlim(min(m[order])-8,max(m[order])+8)
    save(fig,"G8_maiores_deslocamentos")


def g9(R):
    C=R["comparisons"];S1=C["S1"]
    names=["S1 mín.","S1 máx.","S2","S3","S4","S5","S6","S7","S8"]
    vals=[S1["spearman_min"],S1["spearman_max"]]+[C[k]["spearman"] for k in ("S2","S3","S4","S5","S6","S7","S8")]
    fig,ax=plt.subplots(figsize=(WIDTH,4.1),layout="constrained")
    bars=ax.bar(range(9),vals,color=["#9DC3E6"]*2+["#17365D"]*7,edgecolor="black",linewidth=.4,width=.68)
    ax.axhline(.90,color="black",linestyle="--",linewidth=.9,label="Referência (0,90)")
    for i,v in enumerate(vals):ax.text(i,min(v+.012,1.08),br(v,4),ha="center",va="bottom",fontsize=10,rotation=90)
    ax.set_xticks(range(9),names);ax.set_ylim(0,1.15)
    ax.set_ylabel("Correlação de Spearman contra S0");ax.set_xlabel("Cenário")
    ax.yaxis.set_major_formatter(formatter(1));ax.legend(loc="upper center",bbox_to_anchor=(.5,-.18),frameon=False)
    save(fig,"G9_sensibilidade_spearman")


def generate(R):
    g1(R);g2(R);g3(R);g4(R);g5(R);g6(R);g7(R);g8(R);g9(R)
