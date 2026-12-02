--!strict
-- RateLimit - a token bucket per player. Holds at most `burst` requests; refills at `perSecond`.

local RateLimit = {}

export type Bucket = { tokens: number, at: number }

function RateLimit.new(burst: number, now: number): Bucket
	return { tokens = burst, at = now }
end

--- Takes one token if there is one. False means drop the request.
function RateLimit.take(b: Bucket, now: number, perSecond: number, burst: number): boolean
	local elapsed = math.max(now - b.at, 0)
	b.tokens = math.min(b.tokens + elapsed * perSecond, burst)
	b.at = now
	if b.tokens < 1 then
		return false
	end
	b.tokens -= 1
	return true
end

return RateLimit
