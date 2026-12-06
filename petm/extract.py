import json, sys, numpy as np, netCDF4 as nc, os
J = os.path.expanduser('~/cgenie-work/jobs')
runs = json.loads(sys.argv[1])   # list of dicts: id, job, label, total, dur, d13c
out = {'runs': [], 'notes': 'cGENIE cupcake p0055c (eb_go_gs_ac_bg) output, extracted unchanged except unit conversion and rounding'}
def res(job, name, cols):
    a = np.loadtxt(f'{J}/{job}/output/biogem/biogem_series_{name}.res', comments='%')
    return a[:, 0], [a[:, c] for c in cols]
def r(x, d): return [None if (v is None or not np.isfinite(v)) else round(float(v), d) for v in x]
grid = None
for R in runs:
    job = R['job']; s = {}
    t, (p,) = res(job, 'atm_pCO2', [2]); s['t'] = r(t, 1); s['pco2'] = r(p * 1e6, 1)
    _, (v,) = res(job, 'atm_temp', [1]); s['sat'] = r(v, 2)
    _, (v, w, b) = res(job, 'ocn_temp', [1, 2, 3]); s['sst'] = r(w, 2); s['bent'] = r(b, 2); s['ocnt'] = r(v, 2)
    _, (v,) = res(job, 'misc_surpH', [1]); s['ph'] = r(v, 4)
    _, (v,) = res(job, 'carb_sur_ohm_cal', [1]); s['omega'] = r(v, 3)
    _, (g, su, be) = res(job, 'ocn_O2', [2, 3, 4]); s['o2'] = r(g * 1e6, 2); s['o2ben'] = r(be * 1e6, 2)
    _, (v,) = res(job, 'atm_pCO2_13C', [2]); s['d13atm'] = r(v, 3)
    _, (v,) = res(job, 'ocn_DIC_13C', [3]); s['d13sur'] = r(v, 3)
    _, (v,) = res(job, 'misc_opsi', [2]); s['amoc'] = r(v, 2)
    d2 = nc.Dataset(f'{J}/{job}/output/biogem/fields_biogem_2d.nc')
    d3 = nc.Dataset(f'{J}/{job}/output/biogem/fields_biogem_3d.nc')
    temp = d3.variables['ocn_temp'][:]
    mask = ~np.ma.getmaskarray(temp[0, 0])
    nlev = (~np.ma.getmaskarray(temp[0])).sum(axis=0)  # wet levels per column
    if grid is None:
        zt = d3.variables['zt'][:]
        depth = np.where(nlev > 0, np.array([zt[max(n - 1, 0)] for n in nlev.ravel()]).reshape(nlev.shape), 0)
        grid = {'lat': r(d3.variables['lat'][:], 2), 'lon': r(d3.variables['lon'][:], 1),
                'ocean': mask.astype(int).ravel().tolist(), 'depth': [int(x) for x in depth.ravel()]}
    def bottom(a):  # a: (zt,lat,lon) masked
        o = np.full(a.shape[1:], np.nan)
        for j in range(a.shape[1]):
            for i in range(a.shape[2]):
                n = nlev[j, i]
                if n > 0: o[j, i] = a[n - 1, j, i]
        return o
    def surf(a): return np.where(mask, np.ma.filled(a[0], np.nan), np.nan)
    sl = {'t': r(d3.variables['time'][:], 1), 'sat': [], 'sst': [], 'ph': [], 'omega': [], 'o2ben': [], 'omegaben': [], 'o2mid': [], 'bent': []}
    for k in range(len(sl['t'])):
        sl['sat'].append(r(np.ma.filled(d2.variables['atm_temp'][k], np.nan).ravel(), 1))
        sl['sst'].append(r(surf(d3.variables['ocn_temp'][k]).ravel(), 1))
        sl['ph'].append(r(surf(d3.variables['misc_pH'][k]).ravel(), 3))
        sl['omega'].append(r(surf(d3.variables['carb_ohm_cal'][k]).ravel(), 2))
        sl['o2ben'].append(r((bottom(d3.variables['ocn_O2'][k]) * 1e6).ravel(), 1))
        sl['omegaben'].append(r(bottom(d3.variables['carb_ohm_cal'][k]).ravel(), 2))
        sl['bent'].append(r(bottom(d3.variables['ocn_temp'][k]).ravel(), 2))
        o2 = d3.variables['ocn_O2'][k, 5]  # ~640 m layer
        sl['o2mid'].append(r((np.ma.filled(o2, np.nan) * 1e6).ravel(), 1))
    out['runs'].append({**{k: R[k] for k in R if k != 'job'}, 'series': s, 'slices': sl})
out['grid'] = grid
json.dump(out, open(sys.argv[2], 'w'), separators=(',', ':'))
print('wrote', sys.argv[2], os.path.getsize(sys.argv[2]))
