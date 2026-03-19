declare module '../../utils/imageQuality' {
  export interface QualityResult {
    level: '' | 'good' | 'ok' | 'bad'
    label: string
    hint: string
    score?: number
  }

  export function checkImageQuality(imagePath: string): Promise<QualityResult>
}

