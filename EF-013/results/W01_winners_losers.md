cat      catastrophic_loser  ordinary_loser  breakeven  ordinary_winner  exceptional_winner
part                                                                                       
DEV                      27              60         32               74                  28
EXPOSED                   0              12          6               15                   2
HOLD                     19              48         25               51                  10
VAL                       2              15          6               19                   0

## Median pre-entry features by category (all periods)
cat          catastrophic_loser  ordinary_loser  breakeven  ordinary_winner  exceptional_winner
ret_a                   -0.0161         -0.0171    -0.0157          -0.0148             -0.0304
ret_b                   -0.0025         -0.0035    -0.0025          -0.0018             -0.0175
rel                     -0.0140         -0.0125    -0.0124          -0.0128             -0.0138
rel_z60                 -1.5930         -1.7803    -1.7657          -1.8044             -1.4648
resid_z                 -1.3765         -1.6947    -1.6722          -1.7481             -1.3628
a_r3                    -0.0266         -0.0111    -0.0140          -0.0150             -0.0536
a_r5                    -0.0388         -0.0096    -0.0112          -0.0168             -0.0641
a_r10                   -0.0261         -0.0149    -0.0085          -0.0150             -0.0656
a_r20                   -0.0386         -0.0186     0.0021          -0.0186             -0.0986
a_r60                   -0.0855         -0.0031     0.0080          -0.0194             -0.1938
rel_r5                  -0.0175         -0.0135    -0.0108          -0.0132             -0.0223
rel_r20                 -0.0191         -0.0157    -0.0093          -0.0156             -0.0300
rel_r60                 -0.0198         -0.0210    -0.0195          -0.0220             -0.0437
a_relvol                 1.2348          1.1107     1.0390           1.1379              1.1055
b_relvol                 1.0888          0.9968     1.0236           1.0689              1.0016
a_clv                    0.1974          0.1290     0.1339           0.2088              0.1745
b_clv                    0.4542          0.3406     0.4419           0.4839              0.1751
a_intraday              -0.0177         -0.0151    -0.0140          -0.0125             -0.0273
a_gap_t                  0.0013         -0.0004    -0.0013          -0.0022             -0.0102
vix                     31.9800         20.0200    17.1400          22.1300             44.4100
vix_chg                  0.1450          0.3400     0.3700           0.1800              2.1700
vix_r5                   0.0399         -0.0071     0.0268           0.0256              0.0372
vix_term                 0.9774          0.9169     0.8767           0.9214              1.0355
credit_r1                0.0003         -0.0011    -0.0014          -0.0013             -0.0122
credit_r5               -0.0049         -0.0003    -0.0003          -0.0015             -0.0158
ig_r5                   -0.0024         -0.0000     0.0008          -0.0008             -0.0056
y10_chg1                -0.0150         -0.0200    -0.0100           0.0000             -0.0400
y10_chg5                -0.0300          0.0000    -0.0200          -0.0200             -0.1000
y2_chg1                  0.0000          0.0000     0.0000           0.0000             -0.0150
uup_r5                   0.0024          0.0028    -0.0027          -0.0019              0.0008
breadth_r1              -0.0049         -0.0033    -0.0030          -0.0032             -0.0047
kre_rel1                -0.0126         -0.0127    -0.0171          -0.0131             -0.0232
a_ma200                 -0.0968         -0.0040     0.0531          -0.0122             -0.2298
b_ma200                 -0.0656          0.0290     0.0586           0.0254             -0.1764
a_dd252                 -0.2054         -0.0889    -0.0618          -0.1119             -0.3390
a_low20                  0.0375          0.0297     0.0370           0.0324              0.0398
a_vol20                  0.3547          0.2233     0.2143           0.2251              0.4402
atr14_pct                0.0296          0.0193     0.0178           0.0206              0.0409
corr60                   0.8979          0.8792     0.8621           0.8837              0.9135
beta60                   1.0616          1.1885     1.2419           1.1871              1.0800
dow                      2.0000          2.0000     2.0000           2.0000              1.0000
tdays_to_me             13.5000         11.0000    10.0000          10.0000             12.0000

## Univariate Spearman rank correlation with trade net return (DEV ranked; OOS = 2013-2026)
    feature  rho_DEV  p_DEV  rho_OOS  p_OOS  n_OOS  sign_holds
   kre_rel1   -0.276  0.002   -0.019  0.779    230        True
    a_gap_t   -0.195  0.004   -0.141  0.033    230        True
        vix    0.160  0.017    0.055  0.408    230        True
    a_dd252   -0.167  0.020   -0.062  0.346    230        True
  atr14_pct    0.154  0.022    0.036  0.583    230        True
      a_r60   -0.151  0.027   -0.048  0.467    230        True
      ret_a   -0.143  0.034   -0.088  0.183    230        True
    rel_r60   -0.144  0.035   -0.054  0.414    230        True
    a_ma200   -0.148  0.037   -0.005  0.941    230        True
  credit_r1   -0.198  0.038   -0.147  0.026    230        True
    a_vol20    0.131  0.052    0.001  0.985    230        True
    rel_r20   -0.127  0.061   -0.054  0.413    230        True
      ret_b   -0.122  0.071   -0.102  0.123    230        True
    b_ma200   -0.126  0.076   -0.008  0.899    230        True
    vix_chg    0.112  0.095    0.102  0.125    230        True
 breadth_r1   -0.126  0.113    0.091  0.167    230       False
       a_r3   -0.105  0.119   -0.107  0.107    230        True
     corr60    0.104  0.127   -0.036  0.588    230       False
      b_clv   -0.103  0.127   -0.005  0.940    230        True
      a_r20   -0.081  0.234   -0.080  0.229    230        True
        rel   -0.080  0.237    0.035  0.603    230       False
     rel_r5   -0.071  0.292   -0.034  0.606    230        True
     beta60   -0.054  0.430    0.019  0.769    230       False
    a_low20    0.049  0.475   -0.098  0.140    230       False
      a_r10   -0.047  0.491   -0.030  0.649    230        True
       a_r5   -0.045  0.510   -0.120  0.068    230        True
   y10_chg5   -0.042  0.532   -0.124  0.060    230        True
    resid_z   -0.040  0.563    0.060  0.365    230       False
tdays_to_me   -0.039  0.569   -0.084  0.203    230        True
   a_relvol   -0.034  0.616    0.024  0.717    230       False
     vix_r5    0.033  0.623    0.106  0.109    230        True
  credit_r5   -0.046  0.633   -0.091  0.168    230        True
     uup_r5   -0.042  0.663   -0.068  0.301    230        True
 a_intraday   -0.020  0.770   -0.016  0.810    230        True
   b_relvol   -0.020  0.771    0.077  0.243    230       False
    rel_z60   -0.020  0.772    0.058  0.380    230       False
        dow   -0.018  0.788    0.024  0.714    230       False
      a_clv   -0.008  0.909    0.120  0.070    230       False
      ig_r5   -0.008  0.911   -0.094  0.154    230        True
    y2_chg1   -0.005  0.939   -0.049  0.463    230        True
   y10_chg1    0.004  0.952   -0.057  0.394    230       False
   vix_term    0.002  0.982    0.049  0.458    230        True

DEV features with p<0.10: 15; sign holds OOS: 15; OOS p<0.05 with same sign: 2
Expected false positives at p<0.10 among 42 features: 4.2

## DEV OLS (standardized)
            Coef.  Std.Err.       z   P>|z|  [0.025  0.975]
const      0.0023    0.0024  0.9256  0.3547 -0.0025  0.0070
kre_rel1  -0.0084    0.0034 -2.4908  0.0127 -0.0150 -0.0018
a_gap_t   -0.0071    0.0033 -2.1711  0.0299 -0.0134 -0.0007
vix       -0.0054    0.0100 -0.5362  0.5918 -0.0249  0.0142
a_dd252    0.0001    0.0046  0.0198  0.9842 -0.0088  0.0090
atr14_pct  0.0056    0.0074  0.7552  0.4501 -0.0089  0.0201
a_r60     -0.0027    0.0037 -0.7330  0.4636 -0.0099  0.0045
OOS: corr(pred, net) +0.104, n 230; top-half pred mean net -0.010% vs bottom-half -0.115%
  ablate kre_rel1    : OOS corr without it +0.144
  ablate a_gap_t     : OOS corr without it +0.048
  ablate vix         : OOS corr without it +0.107
  ablate a_dd252     : OOS corr without it +0.104
  ablate atr14_pct   : OOS corr without it +0.112
  ablate a_r60       : OOS corr without it +0.093

## Catastrophic-loss filters (DEV pick, OOS check). Kept share of exceptional winners vs catastrophic losers
kre_rel1     < -0.0012: DEV keeps 68% exc winners / 41% cat losers | OOS keeps 83% / 76%; OOS mean net kept -0.097% vs all -0.062%
credit_r1    < +0.0053: DEV keeps 71% exc winners / 48% cat losers | OOS keeps 100% / 76%; OOS mean net kept +0.027% vs all -0.062%
vix_chg      > -0.6900: DEV keeps 89% exc winners / 70% cat losers | OOS keeps 92% / 62%; OOS mean net kept -0.005% vs all -0.062%
b_clv        < +0.7949: DEV keeps 96% exc winners / 78% cat losers | OOS keeps 83% / 81%; OOS mean net kept -0.063% vs all -0.062%
credit_r5    < +0.0135: DEV keeps 71% exc winners / 56% cat losers | OOS keeps 100% / 95%; OOS mean net kept -0.058% vs all -0.062%

## Volatility prediction (K: does the signal predict volatility rather than direction?)
DEV: next-day |IWM ret| after signal 1.84% vs other days 1.15% (ratio 1.60); matched on SPY decile: +0.59 pp
VAL: next-day |IWM ret| after signal 0.91% vs other days 0.76% (ratio 1.19); matched on SPY decile: +0.10 pp
HOLD: next-day |IWM ret| after signal 1.65% vs other days 1.11% (ratio 1.49); matched on SPY decile: +0.49 pp
EXPOSED: next-day |IWM ret| after signal 1.21% vs other days 0.98% (ratio 1.24); matched on SPY decile: +0.18 pp
