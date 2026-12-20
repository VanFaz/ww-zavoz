(* Линейный регистр сдвига. Коэффициенты группы 41, подгруппы 2. *)
ClearAll[x, modPower, runRegister];

modPower[base_, exponent_Integer, identity_, multiply_] :=
  Module[{result = identity, current = base, n = exponent},
    While[n > 0,
      If[OddQ[n], result = multiply[result, current]];
      current = multiply[current, current];
      n = Quotient[n, 2];
    ];
    result
  ];

runRegister[p_Integer] := Module[
  {a = 412, b = 5, c = 2, initial = {0, 0, 1}, index = 2027,
   f, companion, identity = IdentityMatrix[3], reduce, polyPower, matrixPower,
   step, value, matrixValue, common, columns, butlerMatrix, rank, factors,
   linearFactors, root, roots, coefficientVector, system, vars, rhs, equations,
   solution, betas, explicitValue, bound, primeDivisors, order},

  f = x^3 - a x^2 + b x + c;
  companion = {{0, 0, -c}, {1, 0, -b}, {0, 1, a}};
  reduce[expr_] := PolynomialMod[PolynomialRemainder[Expand[expr], f, x, Modulus -> p], p];
  polyPower[base_, exponent_] :=
    modPower[reduce[base], exponent, 1, Function[{left, right}, reduce[left right]]];
  matrixPower[exponent_] := modPower[Mod[companion, p], exponent, identity,
    Function[{left, right}, Mod[left . right, p]]];

  step[state_] := {state[[2]], state[[3]],
    Mod[a state[[3]] - b state[[2]] - c state[[1]], p]};
  value = First[Nest[step, initial, index]];
  matrixValue = First[Mod[initial . MatrixPower[companion, index], p]];
  If[value =!= matrixValue, Print["Расчёты S2027 разошлись."]; Return[$Failed]];

  common = PolynomialGCD[f, D[f, x], Modulus -> p];
  columns = Prepend[Table[
    PadRight[CoefficientList[reduce[polyPower[x, i p] - x^i], x], 3],
    {i, 1, 2}], {0, 0, 0}];
  butlerMatrix = Reverse[Transpose[columns]];
  rank = MatrixRank[butlerMatrix, Modulus -> p];
  Print["p = ", p, ", S2027 = ", value, ", НОД(f, f') = ", common];
  Print["Матрица Батлера = ", butlerMatrix, ", ранг = ", rank];

  If[Exponent[common, x] != 0 || rank != 2,
    factors = First /@ FactorList[f, Modulus -> p];
    linearFactors = Select[factors, Exponent[#, x] == 1 &];
    root = Min[(Mod[-Coefficient[#, x, 0] PowerMod[Coefficient[#, x, 1], -1, p], p] &) /@
      linearFactors];
    If[Mod[f /. x -> root, p] =!= 0, Return[$Failed]];
    Print["Многочлен приводим. Корень в GF(p) = ", root];
    Return[value];
  ];

  roots = Table[polyPower[x, p^i], {i, 0, 2}];
  Print["Многочлен неприводим. Корни в базисе (1, α, α²) = ",
    (PadRight[CoefficientList[#, x], 3] &) /@ roots];
  coefficientVector[expr_] := PadRight[CoefficientList[expr, x], 3];
  columns = Flatten[Table[
    Flatten[Table[coefficientVector[reduce[polyPower[roots[[j]], i] x^k]], {i, 0, 2}]],
    {j, 1, 3}, {k, 0, 2}], 1];
  system = Transpose[columns];
  vars = Table[Unique["beta"], {9}];
  rhs = {0, 0, 0, 0, 0, 0, 1, 0, 0};
  equations = MapThread[Equal, {system . vars, rhs}];
  solution = Solve[equations, vars, Modulus -> p];
  If[Length[solution] != 1, Return[$Failed]];
  betas = Mod[Partition[vars /. First[solution], 3], p];
  Print["Коэффициенты системы: ", betas];
  explicitValue = reduce[Total[MapThread[
    (Dot[#1, {1, x, x^2}] #2) &, {betas, polyPower[#, index] & /@ roots}]]];
  If[explicitValue =!= value, Print["Ошибка проверки явной формулы."]; Return[$Failed]];
  Print["Проверка по явной формуле: S2027 = ", explicitValue];

  bound = p^3 - 1;
  primeDivisors = Union[First /@ FactorInteger[p - 1], First /@ FactorInteger[p^2 + p + 1]];
  order = bound;
  If[matrixPower[order] =!= identity, Return[$Failed]];
  Do[
    While[Mod[order, q] == 0 && matrixPower[Quotient[order, q]] === identity,
      order = Quotient[order, q];
    ],
    {q, primeDivisors}
  ];
  If[AnyTrue[Select[primeDivisors, Divisible[order, #] &],
       matrixPower[Quotient[order, #]] === identity &], Return[$Failed]];
  Print["Главный период = ", order, ", период импульсной последовательности = ", order];
  value
];

Scan[runRegister, {43, 101, 2027, 12097171, 10461401807, 53233938250151360833}];
