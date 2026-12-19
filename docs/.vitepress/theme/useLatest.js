// 构建摘要在构建时直接打进页面：慢网/断网也能立刻看到版本与条数，
// 不再依赖运行时 fetch latest.json。
import snapshot from '../../../latest.json'

export const latestSnapshot = snapshot
