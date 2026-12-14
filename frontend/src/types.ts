export interface Profile {
  name: string
  role: string
  headline_back: string
  headline_front: string
  intro: string
  about_intro: string
  about_background: string
  philosophy: string
  email: string
  phone: string
  location: string
}
export interface Milestone { id: number; period: string; title: string; description: string; position: number }
export interface Skill { id: number; name: string; category: string; description: string; position: number }
export interface Project {
  id: number; title: string; kind: string; year: string; summary: string
  achievement: string; link: string; image_url: string; position: number
}
export interface Portfolio { profile: Profile; milestones: Milestone[]; skills: Skill[]; projects: Project[] }
export interface Message { id: number; name: string; email: string; body: string; is_read: boolean; created_at: string }
