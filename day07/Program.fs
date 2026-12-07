open System
open System.Collections.Generic
open System.IO
open System.Numerics
open System.Text.RegularExpressions

[<Struct>]
type Rat =
    val Num: bigint
    val Den: bigint

    new(num: bigint, den: bigint) =
        if den.IsZero then
            invalidArg "den" "Denominator cannot be zero"

        let n, d = if den.Sign < 0 then (-num, -den) else (num, den)
        if n.IsZero then
            { Num = 0I; Den = 1I }
        else
            let g = BigInteger.GreatestCommonDivisor(BigInteger.Abs(n), d)
            { Num = n / g; Den = d / g }

    static member Zero = Rat(0I, 1I)
    static member One = Rat(1I, 1I)
    static member FromInt64(v: int64) = Rat(bigint v, 1I)
    member this.IsZero = this.Num.IsZero
    member this.IsInteger = this.Den = 1I

    static member (+)(a: Rat, b: Rat) =
        Rat(a.Num * b.Den + b.Num * a.Den, a.Den * b.Den)

    static member (-)(a: Rat, b: Rat) =
        Rat(a.Num * b.Den - b.Num * a.Den, a.Den * b.Den)

    static member (*)(a: Rat, b: Rat) =
        Rat(a.Num * b.Num, a.Den * b.Den)

    static member (/)(a: Rat, b: Rat) =
        Rat(a.Num * b.Den, a.Den * b.Num)

type LinearRow =
    { Coeffs: Dictionary<string, Rat>
      mutable RhsX: Rat
      mutable RhsY: Rat }

let parseEquations (lines: string seq) =
    let atRx = Regex(@"^(\S+) is at (-?\d+),(-?\d+)$")
    let offsetRx = Regex(@"^(\S+) is ([+-]?\d+),([+-]?\d+) from (\S+)$")
    let betweenRx = Regex(@"^(\S+) is between (\S+) and (\S+)$")

    let rows = ResizeArray<LinearRow>()

    let addTerm (coeffs: Dictionary<string, Rat>) (name: string) (delta: Rat) =
        match coeffs.TryGetValue(name) with
        | true, existing ->
            let updated = existing + delta
            if updated.IsZero then coeffs.Remove(name) |> ignore
            else coeffs[name] <- updated
        | false, _ ->
            if not delta.IsZero then
                coeffs[name] <- delta

    for raw in lines do
        let line = raw.Trim()
        if line <> "" then
            let mAt = atRx.Match(line)
            if mAt.Success then
                let coeffs = Dictionary<string, Rat>()
                coeffs[mAt.Groups[1].Value] <- Rat.One
                rows.Add(
                    { Coeffs = coeffs
                      RhsX = Rat.FromInt64(int64 mAt.Groups[2].Value)
                      RhsY = Rat.FromInt64(int64 mAt.Groups[3].Value) }
                )
            else
                let mOff = offsetRx.Match(line)
                if mOff.Success then
                    let coeffs = Dictionary<string, Rat>()
                    addTerm coeffs mOff.Groups[1].Value Rat.One
                    addTerm coeffs mOff.Groups[4].Value (Rat.FromInt64(-1L))
                    rows.Add(
                        { Coeffs = coeffs
                          RhsX = Rat.FromInt64(int64 mOff.Groups[2].Value)
                          RhsY = Rat.FromInt64(int64 mOff.Groups[3].Value) }
                    )
                else
                    let mBet = betweenRx.Match(line)
                    if mBet.Success then
                        let coeffs = Dictionary<string, Rat>()
                        addTerm coeffs mBet.Groups[1].Value (Rat.FromInt64(2L))
                        addTerm coeffs mBet.Groups[2].Value (Rat.FromInt64(-1L))
                        addTerm coeffs mBet.Groups[3].Value (Rat.FromInt64(-1L))
                        rows.Add(
                            { Coeffs = coeffs
                              RhsX = Rat.Zero
                              RhsY = Rat.Zero }
                        )
                    else
                        failwithf "Unrecognized rule: %s" line

    rows

let eliminateWith (target: LinearRow) (pivotVar: string) (pivotRow: LinearRow) =
    match target.Coeffs.TryGetValue(pivotVar) with
    | false, _ -> ()
    | true, factor ->
        target.Coeffs.Remove(pivotVar) |> ignore
        for kv in pivotRow.Coeffs do
            if kv.Key <> pivotVar then
                let delta = factor * kv.Value
                match target.Coeffs.TryGetValue(kv.Key) with
                | true, cur ->
                    let nextVal = cur - delta
                    if nextVal.IsZero then target.Coeffs.Remove(kv.Key) |> ignore
                    else target.Coeffs[kv.Key] <- nextVal
                | false, _ ->
                    target.Coeffs[kv.Key] <- Rat.Zero - delta
        target.RhsX <- target.RhsX - factor * pivotRow.RhsX
        target.RhsY <- target.RhsY - factor * pivotRow.RhsY

let solveLinearSystem (rows: ResizeArray<LinearRow>) =
    let pivots = Dictionary<string, LinearRow>()
    let order = ResizeArray<string>()

    // Forward elimination: new pivot rows only depend on variables added later or free variables.
    for row in rows do
        let mutable nextPivot =
            row.Coeffs.Keys |> Seq.tryFind (fun k -> pivots.ContainsKey(k))

        while nextPivot.IsSome do
            let pv = nextPivot.Value
            eliminateWith row pv pivots[pv]
            nextPivot <- row.Coeffs.Keys |> Seq.tryFind (fun k -> pivots.ContainsKey(k))

        if row.Coeffs.Count = 0 then
            if not row.RhsX.IsZero || not row.RhsY.IsZero then
                failwith "Inconsistent linear system"
        else
            let pivotVar = row.Coeffs.Keys |> Seq.head
            let pivotCoeff = row.Coeffs[pivotVar]
            let inv = Rat.One / pivotCoeff
            for k in List<string>(row.Coeffs.Keys) do
                row.Coeffs[k] <- row.Coeffs[k] * inv
            row.RhsX <- row.RhsX * inv
            row.RhsY <- row.RhsY * inv
            pivots[pivotVar] <- row
            order.Add(pivotVar)

    // Single backward pass produces exact RREF.
    for i = order.Count - 1 downto 0 do
        let pv = order[i]
        let row = pivots[pv]
        let deps =
            row.Coeffs.Keys
            |> Seq.filter (fun k -> k <> pv && pivots.ContainsKey(k))
            |> Seq.toList
        for dep in deps do
            eliminateWith row dep pivots[dep]

    let solved = Dictionary<string, bigint * bigint>()
    for kv in pivots do
        if kv.Value.Coeffs.Count = 1 && kv.Value.RhsX.IsInteger && kv.Value.RhsY.IsInteger then
            solved[kv.Key] <- (kv.Value.RhsX.Num, kv.Value.RhsY.Num)
    solved

let formatCoord (solved: Dictionary<string, bigint * bigint>) (name: string) =
    match solved.TryGetValue(name) with
    | true, (x, y) -> sprintf "%O,%O" x y
    | false, _ -> "N/A"

[<EntryPoint>]
let main argv =
    let inputPath =
        if argv.Length > 0 then argv[0]
        elif File.Exists("in.txt") then "in.txt"
        else "input.txt"

    let solved = File.ReadAllLines(inputPath) |> parseEquations |> solveLinearSystem
    printfn "Part 1: %s" (formatCoord solved "SHOVEL")
    printfn "Part 2: %s" (formatCoord solved "X")
    0
