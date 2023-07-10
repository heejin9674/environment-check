# Import packages
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path
import rushd as rd
import scipy as sp
import seaborn as sns
from matplotlib.ticker import AutoMinorLocator
from statannot import add_stat_annotation

def custom_density_plot(xcat=0,ycat=0,hue=None,data=None,points = 1e6, hue_order=None,savetitle='',plottitle='',palette='muted',xlim=(0.5*10**0, 1*10**6),ylim = (0.5*10**0, 1*10**6),type=['scatter'],alpha=0.2):
    
    
    # Ensure only necessary data is in the dataframe
    #data = data[data.Condition.isin(hue_order)]

    # reorder dataframe based on hue_order for plotting order purposes
    #data.Condition = pd.Categorical(data.Condition,ordered=True,categories=hue_order) 
    #data_sort = data.sort_values('Condition')

    #Down sample by hue 
    data_per_cond_min = data.groupby([hue])['FSC-A'].count().min()
    min_num = min(data_per_cond_min,points)
    #display(data_per_cond_min)
    #display(data.groupby([hue])['FSC-A'].count().min())
    data = data.groupby([hue]).sample(n=min_num, random_state=1) # pulls number samples that is 'points' or less depending on sample 

    g = sns.JointGrid(data=data, x=xcat, y=ycat, hue=hue, xlim=xlim, ylim=ylim, ratio=3, space=0)
    g = g.plot_marginals(sns.kdeplot, fill=True, alpha=alpha, common_norm=False, log_scale=True, palette=palette)
    ax = g.ax_joint
    ax.set_xscale('log') #log
    ax.set_yscale('log')
    g.ax_marg_x.set_xscale('log')
    g.ax_marg_y.set_yscale('log')

    if 'scatter' in type:
        g = g.plot_joint(sns.scatterplot,s=3,palette=palette, hue_order=hue_order) #scatter plot in middle graph
    
    if 'contour' in type:
        g = g.plot_joint(sns.kdeplot, alpha=0.8,palette=palette, hue_order=hue_order) #contour plot in middle graph 
    
    if 'filled contour' in type:
        g = g.plot_joint(sns.kdeplot, alpha=0.6,shade=True,palette=palette, hue_order=hue_order) #filled contour plot in middle graph 

    sns.move_legend(g.ax_joint, title='Condition', loc='upper left', bbox_to_anchor=(1.35,1), frameon=False)

    #add overall title
    g.fig.suptitle(plottitle)


    plt.show(g)
    return g 

def custom_hist_plot( data_now, parameters, hue=None, palette='flare', hueorder=None, xsize=15, ysize=3, title='', alpha=0.1,legendtitle='Condition', line=[]):
    
    parameterslen = len(parameters) #count number of parameters you want plotted as histograms
    
    
    if parameterslen > 1:
        fig, axes = plt.subplots(1, parameterslen, figsize=(xsize,ysize))
        fig.suptitle(title)
        for i in range(parameterslen):
            if i < (parameterslen-1):
                fig = sns.kdeplot(ax=axes[i],data=data_now,x=parameters[i],hue=hue,log_scale=True,legend=False,fill=True, alpha = alpha,common_norm=False,palette=palette,hue_order=hueorder)
            elif i == (parameterslen-1):
                fig = sns.kdeplot(ax=axes[i],data=data_now,x=parameters[i],hue=hue,log_scale=True,fill=True, alpha = alpha,common_norm=False,palette=palette,hue_order=hueorder, legend=True) 
        if hue != None:
            sns.move_legend(axes[-1], title=legendtitle, loc='upper left', bbox_to_anchor=(1,1), frameon=False)
    elif parameterslen == 1:
            fig = sns.kdeplot(data=data_now,x=parameters[0],y=None, hue=hue,log_scale=True,fill=True, alpha = alpha,common_norm=False,palette=palette,hue_order=hueorder) #reporter and EGFP 
            # Add title
            fig.set_title(title)
            if hue != None:
                sns.move_legend(fig, title=legendtitle, loc='upper left', bbox_to_anchor=(1,1), frameon=False)
    
    if bool(line):
        plt.axvline(line,0,1,ls='--',lw=0.7,color='black',alpha=0.7)

    plt.show(fig)
    return fig

def rename(index):
    if index[1] == '': return index[0]
    else: return index[0] + '_' + index[1]

def calc_stats(df,by,x,stat):
    
    # Filter data to remove log-unfriendly values
    d = df.copy()
    for xi in x: d = d.loc[(d[xi]>0)]

    # Group and compute stats
    grouped = d.groupby(by=by)
    stats = grouped[x].agg(stat).reset_index()

    # Rename columns as 'col_stat'
    stats.columns = stats.columns.map(lambda i: rename(i))

    # Add columns for count and fraction (of total one grouping level up)
    s = grouped[x[0]].count()
    if len(by) > 1:
        s = (s/s.groupby(by[:-1]).transform('sum')).dropna().reset_index(name='Fraction')
        stats = stats.assign(Fraction=s['Fraction'])
    s['Count'] = grouped[x[0]].count().rename('Count').reset_index()['Count']
    stats = stats.assign(Count=s['Count'])

    return stats

def summary_plot( x, y, hue, data,pairs=[], palette = 'muted', order=None, hue_order =None, plottitle="",savetitle = '',save_fig=False, dodge=True,x_rot=0, scientific=True,yscale="linear", stat_text = 'star'):

        #plot all of the replicates of each condtion
        g = sns.stripplot(data=data, x=x, y=y,hue=hue, dodge = dodge, alpha=0.5, palette=palette,size=8,hue_order=hue_order, order=order)  ;

        #Add in the means 
        #sns.barplot(x="reporter", y="eGFP-A_gmean",hue='rec', data=s, estimator=np.mean,capsize=.1,alpha=0.2,errwidth=2,errcolor='gray')
        if dodge==True:
                dodge_amt = 0.5
        else:
                dodge_amt = False 
        
        sns.pointplot(x=x, y=y,hue=hue, data=data, estimator=np.mean, 
                        errorbar='se', capsize=.1,errwidth=2, join=False, markers='_',scale=1.5, dodge = dodge_amt , palette=palette,size=10,hue_order=hue_order, order=order);
        if hue != None:
            sns.move_legend(g, title='Condition', loc='upper left', bbox_to_anchor=(1,1), frameon=False);
        
        #rotate the x-labels
        labels = g.get_xticklabels()
        g.set_xticklabels(labels=labels, rotation=x_rot, ha='right')

        #set the y-scale
        plt.yscale(yscale)

        #make scientific axes 
        if scientific != False:
            if yscale == "linear":
                plt.ticklabel_format(axis='y',style='sci',scilimits=(0,0))

        #Add in the T-tests
        if len(pairs)>0:
            add_stat_annotation(g, data=data, x=x, y=y,hue=hue,
                        box_pairs=pairs, order=order,
                        test='t-test_ind', text_format=stat_text, loc='inside', verbose=2)
        

        plt.title(plottitle)
        
        plt.show(g)
        
        # adjust figure size to accommodate all axes decorations
        plt.tight_layout()

        #save figure
       
        h = g.get_figure()
        if save_fig==True:
                h.savefig('./figs/' + savetitle + '.svg',dpi=300,bbox_inches='tight')

def summary_plot_scatter(x, y, hue, data,pairs=[], palette = 'muted', order=None, hue_order =None, plottitle="",savetitle = '',save_fig=False, dodge=True,x_rot=0, scientific=True,yscale="linear", stat_text = 'star'):
             #plot all of the replicates of each condtion
        g = sns.stripplot(data=data, x=x, y=y,hue=hue, dodge = dodge, alpha=0.5, palette=palette,size=8,hue_order=hue_order, order=order)  ;

        #Add in the means 
        #sns.barplot(x="reporter", y="eGFP-A_gmean",hue='rec', data=s, estimator=np.mean,capsize=.1,alpha=0.2,errwidth=2,errcolor='gray')
        if dodge==True:
                dodge_amt = 0.5
        else:
                dodge_amt = False 
        
        #means and error bars
        sns.pointplot(x=x, y=y,hue=hue, data=data, estimator=np.mean, 
                        errorbar='se', capsize=.1,errwidth=2, join=False, markers='_',scale=1.5, dodge = dodge_amt , palette=palette,size=10,hue_order=hue_order, order=order);
       
       
        if hue != None:
            sns.move_legend(g, title='Condition', loc='upper left', bbox_to_anchor=(1,1), frameon=False);
        
        #rotate the x-labels
        labels = g.get_xticklabels()
        g.set_xticklabels(labels=labels, rotation=x_rot, ha='right')

        #set the y-scale
        plt.yscale(yscale)

        #make scientific axes 
        if scientific != False:
            if yscale == "linear":
                plt.ticklabel_format(axis='y',style='sci',scilimits=(0,0))

        #Add in the T-tests
        if len(pairs)>0:
            add_stat_annotation(g, data=data, x=x, y=y,hue=hue,
                        box_pairs=pairs, order=order,
                        test='t-test_ind', text_format=stat_text, loc='inside', verbose=2)
        

        plt.title(plottitle)
        
        plt.show(g)
        
        # adjust figure size to accommodate all axes decorations
        plt.tight_layout()

        #save figure
       
        h = g.get_figure()
        if save_fig==True:
                h.savefig('./figs/' + savetitle + '.svg',dpi=300,bbox_inches='tight')