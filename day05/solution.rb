# frozen_string_literal: true

MAX_DISPLAY = 9999

def parse_buttons(raw)
  raw.scan(/\[([^\]]+)\]/).flatten.map do |token|
    case token
    when 'oct'
      ->(x) { x.to_s(8).to_i }
    when 'bksp'
      ->(x) { x / 10 }
    when /\A\*(.+)\z/
      factor = Regexp.last_match(1).to_i
      ->(x) { x * factor }
    when %r{\A/(.+)\z}
      divisor = Regexp.last_match(1).to_i
      ->(x) { divisor.zero? ? 0 : x / divisor }
    when /\A(.+)->(.+)\z/
      src = Regexp.last_match(1)
      dst = Regexp.last_match(2)
      ->(x) { x.to_s.gsub(src, dst).to_i }
    else
      suffix = token
      val = suffix.to_i
      ->(x) { x.zero? ? val : (x.to_s + suffix).to_i }
    end
  end
end

def part1(buttons)
  seen = { 0 => true }
  frontier = [0]

  3.times do
    next_frontier = []
    frontier.each do |cur|
      buttons.each do |btn|
        nxt = btn.call(cur)
        next if seen[nxt]

        seen[nxt] = true
        next_frontier << nxt
      end
    end
    frontier = next_frontier
  end

  seen.keys.sum
end

def part2(buttons)
  visited = Array.new(MAX_DISPLAY + 1, false)
  visited[0] = true
  queue = [0]
  idx = 0
  total = 0

  while idx < queue.length
    cur = queue[idx]
    idx += 1
    total += cur

    buttons.each do |btn|
      nxt = btn.call(cur)
      next if nxt > MAX_DISPLAY || visited[nxt]

      visited[nxt] = true
      queue << nxt
    end
  end

  total
end

input_path = ARGV[0] || File.join(__dir__, File.exist?(File.join(__dir__, 'in.txt')) ? 'in.txt' : 'input.txt')
buttons = parse_buttons(File.read(input_path, encoding: 'UTF-8'))

puts "Part 1: #{part1(buttons)}"
puts "Part 2: #{part2(buttons)}"
