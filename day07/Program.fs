open System
open System.Collections.Generic
open System.IO
open System.Text.RegularExpressions

type Rule =
    | Fixed of int64 * int64
    | Offset of string * int64 * int64
    | Between of string * string

let parseRules (lines: string seq) =
    let rules = Dictionary<string, Rule>()
    let atRx = Regex(@"^(\S+) is at (-?\d+),(-?\d+)$")
    let offsetRx = Regex(@"^(\S+) is ([+-]?\d+),([+-]?\d+) from (\S+)$")
    let betweenRx = Regex(@"^(\S+) is between (\S+) and (\S+)$")

    for raw in lines do
        let line = raw.Trim()
        if line <> "" then
            let mAt = atRx.Match(line)
            if mAt.Success then
                rules[mAt.Groups[1].Value] <-
                    Fixed(int64 mAt.Groups[2].Value, int64 mAt.Groups[3].Value)
            else
                let mOff = offsetRx.Match(line)
                if mOff.Success then
                    rules[mOff.Groups[1].Value] <-
                        Offset(mOff.Groups[4].Value, int64 mOff.Groups[2].Value, int64 mOff.Groups[3].Value)
                else
                    let mBet = betweenRx.Match(line)
                    if mBet.Success then
                        rules[mBet.Groups[1].Value] <-
                            Between(mBet.Groups[2].Value, mBet.Groups[3].Value)
                    else
                        failwithf "Unrecognized rule: %s" line

    rules

let createResolver (rules: Dictionary<string, Rule>) =
    let memo = Dictionary<string, int64 * int64>()

    let rec resolve name =
        match memo.TryGetValue(name) with
        | true, coords -> coords
        | false, _ ->
            let coords =
                match rules[name] with
                | Fixed(x, y) -> (x, y)
                | Offset(src, dx, dy) ->
                    let sx, sy = resolve src
                    (sx + dx, sy + dy)
                | Between(a, b) ->
                    let ax, ay = resolve a
                    let bx, by = resolve b
                    ((ax + bx) / 2L, (ay + by) / 2L)

            memo[name] <- coords
            coords

    resolve

let solvePart1 (rules: Dictionary<string, Rule>) =
    let resolve = createResolver rules
    let x, y = resolve "SHOVEL"
    sprintf "%d,%d" x y

let solvePart2 (_rules: Dictionary<string, Rule>) =
    // Unlocked after solving Part 1.
    "0"

[<EntryPoint>]
let main argv =
    let inputPath =
        if argv.Length > 0 then argv[0]
        elif File.Exists("in.txt") then "in.txt"
        else "input.txt"

    let rules = File.ReadAllLines(inputPath) |> parseRules
    printfn "Part 1: %s" (solvePart1 rules)
    printfn "Part 2: %s" (solvePart2 rules)
    0
