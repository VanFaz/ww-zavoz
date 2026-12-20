(* Прогоны на 6 и 1024 бита. Контрольные кандидаты, t, a, b совпадают с Python-расчетом. *)
ClearAll[passesRound, rabinMiller, runDH];

passesRound[p_, m_, b_, a_] := Module[{z = PowerMod[a, m, p], j = 0},
  If[z == 1 || z == p - 1, Return[True]];
  While[j < b - 1,
    j++;
    z = Mod[z^2, p];
    If[z == 1, Return[False]];
    If[z == p - 1, Return[True]];
  ];
  False
];

rabinMiller[p_] := Module[{small = {2, 3, 5, 7, 11, 13, 17, 19},
                          b = 0, m = p - 1, bases = {}, a},
  If[MemberQ[small, p], Return[True]];
  If[AnyTrue[small, Divisible[p, #] &], Return[False]];
  While[EvenQ[m], m = Quotient[m, 2]; b++];
  Do[
    a = RandomInteger[{2, p - 2}];
    While[MemberQ[bases, a], a = RandomInteger[{2, p - 2}]];
    AppendTo[bases, a];
    If[!passesRound[p, m, b, a], Return[False]],
    {5}
  ];
  True
];

runDH[{start_, t_, a_, b_}] := Module[
  {p = start, k, mn, pi, s, ki, kp, g = 3, aki, publicA, publicB, keyA, keyB},
  While[!rabinMiller[p], p += 2];
  k = p - 1;
  mn = FactorInteger[k];
  pi = First /@ mn;
  s = Length[pi];
  ki = k / pi;
  kp = EulerPhi[k];
  Print["bits = ", IntegerLength[p, 2], ", p = ", p, ", steps +2 = ", (p - start)/2];
  Print["k = ", k, ", mn = ", mn, ", pi = ", pi, ", s = ", s];
  Print["ki = ", ki, ", kp = ", kp, ", kp/k = ", N[kp/k, 3]];

  aki = PowerMod[g, #, p] & /@ ki;
  While[ContainsAny[{1}, aki],
    Print["g = ", g, ", aki = ", aki, ", contains 1: True"];
    g++;
    aki = PowerMod[g, #, p] & /@ ki;
  ];
  Print["g = ", g, ", aki = ", aki, ", contains 1: False"];
  If[GCD[t, k] != 1, Return[$Failed]];
  Print["t = ", t, ", g^t mod p = ", PowerMod[g, t, p]];

  publicA = PowerMod[g, a, p];
  publicB = PowerMod[g, b, p];
  keyA = PowerMod[publicB, a, p];
  keyB = PowerMod[publicA, b, p];
  Print["a = ", a, ", b = ", b, ", A = ", publicA, ", B = ", publicB];
  Print["K_A = ", keyA, ", K_B = ", keyB, ", equal: ", keyA == keyB];
];

SeedRandom[14];
Scan[runDH, {
  {57, 57, 46, 20},
  {145226783058610340412065651140956187834235417451028485656823000695969314089163326072841347180902795613717833219580307101229791093776317551000982288081811430926408527731157086858785073771194279475427918377065540032165430386435484649154263883107370948264299068675780336671881276724816206762451880049366716194165, 90285890401367943936291606755419926201045599187110389893386107163945687289937257378417919912737164956955356210043783759752993106264664146912458298534585977613850202649079720537144658554190377118499744170973372119214805164617799982689683870580688953208073386103372416586324361531046139297333997069266671887899, 617246680163129062400888339889031502664054150302074999810631246872074532038730609906469653375362260774378908564798035720790270905536024346280338319808895828034151309761713906083014774034282151323908378952204835612995652664515160102084940960888138019252013825112773142768147327129649501731171084722331005467, 93528489740093208248853382036597835954358555553880085453637691109594549624518327938066425688173452812014475066934820077180741721447788949044203153084629525633537558385112122633424091762032164899814360374863349916150479474478231740597585913113987466345239042457671564897262697191022786984526120537634486929341}
}];
