import { useQuery } from '@tanstack/react-query'
import { marketApi } from '../lib/api'

export function useMarketData() {
  const factorsQuery = useQuery({
    queryKey: ['factors'],
    queryFn: async () => {
      try {
        const { data } = await marketApi.getFactors()
        return data
      } catch {
        return getMockFactors()
      }
    },
    refetchInterval: 30000,
  })

  const pricesQuery = useQuery({
    queryKey: ['prices'],
    queryFn: async () => {
      try {
        const { data } = await marketApi.getPrices()
        return data
      } catch {
        return getMockPrices()
      }
    },
    refetchInterval: 30000,
  })

  const newsQuery = useQuery({
    queryKey: ['news'],
    queryFn: async () => {
      try {
        const { data } = await marketApi.getNews()
        return data
      } catch {
        return getMockNews()
      }
    },
    refetchInterval: 60000,
  })

  return {
    factors: factorsQuery.data,
    prices: pricesQuery.data,
    news: newsQuery.data,
    isLoading: factorsQuery.isLoading || pricesQuery.isLoading || newsQuery.isLoading,
  }
}

function getMockFactors() {
  return {
    btc_usd: { name: "BTC/USD", value: 82450, unit: "$", delta_24h: 2.34, sparkline: [81000, 81500, 82000, 81800, 82200, 82100, 82450] },
    fear_greed: { name: "Fear & Greed", value: 68, unit: "", delta_24h: 5, sparkline: [55, 58, 62, 60, 65, 66, 68] },
    funding_rate: { name: "Funding Rate", value: 0.0084, unit: "%", delta_24h: 0.002, sparkline: [0.006, 0.007, 0.0075, 0.008, 0.0082, 0.0083, 0.0084] },
    mvrv: { name: "MVRV Ratio", value: 2.18, unit: "x", delta_24h: -0.12, sparkline: [2.35, 2.30, 2.28, 2.25, 2.22, 2.20, 2.18] },
    dxy: { name: "DXY", value: 106.42, unit: "", delta_24h: -0.18, sparkline: [107.1, 106.9, 106.7, 106.5, 106.5, 106.4, 106.42] },
    vix: { name: "VIX", value: 18.24, unit: "", delta_24h: -1.2, sparkline: [22, 21, 20, 19.5, 19, 18.5, 18.24] },
    dvol: { name: "DVOL", value: 52.3, unit: "", delta_24h: 3.1, sparkline: [48, 49, 50, 51, 51.5, 52, 52.3] },
    cb_premium: { name: "CB Premium", value: 0.08, unit: "%", delta_24h: 0.02, sparkline: [0.05, 0.06, 0.065, 0.07, 0.075, 0.078, 0.08] },
    fetched_at: "14:32:00 UTC",
  }
}

function getMockPrices() {
  return {
    BTC: { price: 82450, change24h: 2.34, change7d: 5.2, volume: 35000000000, marketCap: 1620000000000 },
    ETH: { price: 1850, change24h: 1.8, change7d: 4.1, volume: 18000000000, marketCap: 222000000000 },
    SOL: { price: 142, change24h: 3.2, change7d: 8.5, volume: 4500000000, marketCap: 62000000000 },
    BNB: { price: 618, change24h: -0.5, change7d: 1.2, volume: 2100000000, marketCap: 92000000000 },
    MSTR: { price: 1450, change24h: 5.1, change7d: 12.3, volume: 850000000, marketCap: 28000000000 },
    COIN: { price: 285, change24h: 2.1, change7d: 4.8, volume: 1200000000, marketCap: 11000000000 },
  }
}

function getMockNews() {
  return {
    headlines: [
      { title: "Bitcoin surges past $82K as institutional demand accelerates", source: "CoinDesk", time: "2h ago" },
      { title: "BlackRock IBIT sees record $1.2B daily inflows", source: "Bloomberg", time: "3h ago" },
      { title: "Fed signals potential rate cuts in Q2 2026", source: "Reuters", time: "4h ago" },
      { title: "On-chain data shows accumulation pattern returning", source: "CryptoQuant", time: "5h ago" },
      { title: "Options market bets on $100K BTC by end of Q1", source: "The Block", time: "6h ago" },
    ],
    ai_pulse: [
      "Fear & Greed at 68 — greed zone but not extreme",
      "Funding rates rising — long enthusiasm building",
      "DXY weakening — macro tailwind for BTC",
    ],
  }
}
