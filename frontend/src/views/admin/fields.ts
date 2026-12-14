export interface Field {
  key: string
  label: string
  type?: 'text' | 'textarea' | 'number' | 'email' | 'url' | 'image'
  required?: boolean
  max?: number
}

const order: Field = { key: 'position', label: 'Order (lowest first)', type: 'number' }

export const profileFields: Field[] = [
  { key: 'name', label: 'Name', required: true, max: 120 },
  { key: 'role', label: 'Role or subject', required: true, max: 160 },
  { key: 'headline_back', label: 'Headline word behind the portrait', required: true, max: 14 },
  { key: 'headline_front', label: 'Headline word in front', required: true, max: 14 },
  { key: 'intro', label: 'Home page introduction', type: 'textarea', required: true, max: 600 },
  { key: 'about_intro', label: 'About: introduction', type: 'textarea', required: true, max: 2000 },
  { key: 'about_background', label: 'About: background', type: 'textarea', required: true, max: 4000 },
  { key: 'philosophy', label: 'Teaching philosophy', type: 'textarea', required: true, max: 600 },
  { key: 'email', label: 'Public email', type: 'email', required: true },
  { key: 'phone', label: 'Phone', max: 60 },
  { key: 'location', label: 'Location', max: 120 },
]

export const resources: Record<string, { label: string; singular: string; titleKey: string; fields: Field[] }> = {
  milestones: {
    label: 'Background', singular: 'milestone', titleKey: 'title',
    fields: [
      { key: 'period', label: 'When', required: true, max: 40 },
      { key: 'title', label: 'Title', required: true, max: 160 },
      { key: 'description', label: 'Description', type: 'textarea', max: 1000 },
      order,
    ],
  },
  skills: {
    label: 'Expertise', singular: 'skill', titleKey: 'name',
    fields: [
      { key: 'name', label: 'Skill', required: true, max: 120 },
      { key: 'category', label: 'Category', required: true, max: 80 },
      { key: 'description', label: 'Description', type: 'textarea', max: 1000 },
      order,
    ],
  },
  projects: {
    label: 'Projects', singular: 'project', titleKey: 'title',
    fields: [
      { key: 'title', label: 'Title', required: true, max: 160 },
      { key: 'kind', label: 'Type', max: 80 },
      { key: 'year', label: 'Year', max: 20 },
      { key: 'summary', label: 'Summary', type: 'textarea', required: true, max: 2000 },
      { key: 'achievement', label: 'Achievement or result', max: 200 },
      { key: 'link', label: 'Link (https://)', type: 'url', max: 500 },
      { key: 'image_url', label: 'Picture', type: 'image' },
      order,
    ],
  },
}
