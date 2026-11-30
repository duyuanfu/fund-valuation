import { useState, useEffect, useRef } from 'react'
import { Modal, Typography, Input, Button, Tag, Avatar, Space, Tooltip, message } from 'antd'
import {
  CustomerServiceOutlined,
  UserOutlined,
  SendOutlined,
  ClearOutlined,
} from '@ant-design/icons'

const { Text } = Typography

interface ContactModalProps {
  open: boolean
  onClose: () => void
}

interface ChatMessage {
  id: string
  sender: 'user' | 'support'
  text: string
  time: string
}

const STORAGE_KEY = 'fund_cs_chat_messages_v1'

const INITIAL_MESSAGES: ChatMessage[] = [
  {
    id: 'm1',
    sender: 'support',
    text: '您好！我是您的客户服务助手小易 👩‍💼。很高兴为您服务！\n我们支持新账号开通授权、VIP 专属权益咨询、估值计算算法解答与产品功能反馈。请问有什么可以协助您？',
    time: '刚刚',
  },
]

const QUICK_PROMPTS = [
  { label: '🚀 新账号授权审核', prompt: '请问新注册的账号如何快速通过审核并开通权限？' },
  { label: '👑 VIP会员特权与开通', prompt: '请问 VIP 会员包含哪些专属特权？如何开通/升级？' },
  { label: '📊 持仓估值计算疑问', prompt: '请问持仓透视与实时估值的计算逻辑是怎样的？' },
  { label: '💡 功能优化与建议', prompt: '我有系统功能优化和新增指标的建议想要反馈。' },
]

function getNowTimeStr(): string {
  const d = new Date()
  const hours = String(d.getHours()).padStart(2, '0')
  const minutes = String(d.getMinutes()).padStart(2, '0')
  return `${hours}:${minutes}`
}

function getAutoReply(userText: string): string {
  const t = userText.toLowerCase()
  if (t.includes('授权') || t.includes('审核') || t.includes('注册') || t.includes('开通') || t.includes('账号')) {
    return '【新账号授权处理】\n系统已为您登记账号加速审核通道！\n管理员通常在 5-15 分钟内完成审核与基础权限分配。如果您需要极速开通，请直接在此回复您的注册用户名或手机号，后台客服将优先为您处理！'
  }
  if (t.includes('vip') || t.includes('会员') || t.includes('特权') || t.includes('续费') || t.includes('价格')) {
    return '【VIP 会员特权与开通】\nVIP 会员尊享以下专属权益：\n1. 持仓透视与智能诊断：穿透全部底层重仓股与资产大类分布\n2. 智能交叉重合度分析：深度识别不同基金共同持仓风险\n3. 盘中净值实时盯盘预警与智能调仓建议\n\n当前正值产品公测优惠期，已为您自动保留早鸟体验名额，稍后会有专属客服与您对接开通！'
  }
  if (t.includes('估值') || t.includes('计算') || t.includes('误差') || t.includes('算法') || t.includes('净值')) {
    return '【持仓估值测算逻辑】\n系统持仓估值结合各大基金最新季度报告披露的重仓持仓、行业权重配置，以及盘中 A股/港股/美股的实时行情进行穿透式加权计算。\n由于部分基金存在盘中微调仓位，估值与晚间官方净值可能存在微小差异，但能高度反映日内真实盈亏走势，适合盘中决策参考。'
  }
  if (t.includes('建议') || t.includes('反馈') || t.includes('优化') || t.includes('bug') || t.includes('缺陷')) {
    return '【产品反馈与建议】\n非常感谢您的宝贵建议！我们非常重视每一位用户的真实体验。您的反馈已被自动归集至研发与产品优化任务池中，我们会在后续版本持续迭代完善！'
  }
  return `已收到您的咨询：“${userText.length > 28 ? userText.slice(0, 28) + '...' : userText}”。\n在线技术支持与专属客服已收到实时通知，我们会在 5-10 分钟内为您跟进处理！如遇紧急事项，系统已为您在后台提升工单优先级。`
}

export function ContactModal({ open, onClose }: ContactModalProps) {
  const [messages, setMessages] = useState<ChatMessage[]>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY)
      if (saved) {
        const parsed = JSON.parse(saved)
        if (Array.isArray(parsed) && parsed.length > 0) return parsed
      }
    } catch {
      /* ignore */
    }
    return INITIAL_MESSAGES
  })
  const [inputValue, setInputValue] = useState('')
  const [typing, setTyping] = useState(false)
  const [isMobile, setIsMobile] = useState(() => window.innerWidth < 768)

  const messagesEndRef = useRef<HTMLDivElement | null>(null)
  const inputRef = useRef<any>(null)

  useEffect(() => {
    const handleResize = () => setIsMobile(window.innerWidth < 768)
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [])

  const scrollToBottom = (smooth = true) => {
    messagesEndRef.current?.scrollIntoView({ behavior: smooth ? 'smooth' : 'auto' })
  }

  useEffect(() => {
    if (open) {
      setTimeout(() => {
        scrollToBottom(false)
        inputRef.current?.focus?.()
      }, 100)
    }
  }, [open])

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(messages))
    } catch {
      /* ignore */
    }
    scrollToBottom(true)
  }, [messages, typing])

  const handleSend = (textToSend?: string) => {
    const text = (textToSend ?? inputValue).trim()
    if (!text) return

    const userMsg: ChatMessage = {
      id: `u_${Date.now()}`,
      sender: 'user',
      text,
      time: getNowTimeStr(),
    }

    setMessages((prev) => [...prev, userMsg])
    if (!textToSend) {
      setInputValue('')
    }

    // 触发客服回复动效
    setTyping(true)
    setTimeout(() => {
      setTyping(false)
      const replyText = getAutoReply(text)
      const supportMsg: ChatMessage = {
        id: `s_${Date.now()}`,
        sender: 'support',
        text: replyText,
        time: getNowTimeStr(),
      }
      setMessages((prev) => [...prev, supportMsg])
    }, 600)
  }

  const handleClear = () => {
    setMessages(INITIAL_MESSAGES)
    try {
      localStorage.removeItem(STORAGE_KEY)
    } catch {
      /* ignore */
    }
    message.success('已清空聊天记录')
  }

  return (
    <Modal
      title={
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingRight: 24 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <div
              style={{
                width: 28,
                height: 28,
                borderRadius: 8,
                background: 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <CustomerServiceOutlined style={{ color: '#ffffff', fontSize: 14 }} />
            </div>
            <span style={{ fontWeight: 650, color: '#0f172a', fontSize: 16 }}>在线客户支持</span>
            <Tag color="success" style={{ margin: 0, borderRadius: 10, fontSize: 11, padding: '0 8px' }}>
              <span style={{ display: 'inline-block', width: 6, height: 6, borderRadius: '50%', background: '#22c55e', marginRight: 4 }} />
              客服在线
            </Tag>
          </div>
          <Tooltip title="清空聊天记录">
            <Button
              type="text"
              size="small"
              icon={<ClearOutlined />}
              onClick={handleClear}
              style={{ color: '#94a3b8', fontSize: 12 }}
            >
              清空
            </Button>
          </Tooltip>
        </div>
      }
      open={open}
      onCancel={onClose}
      footer={null}
      width={isMobile ? '95%' : 520}
      centered
      destroyOnClose={false}
      styles={{
        body: { padding: '12px 14px 14px 14px' },
      }}
    >
      <div style={{ display: 'flex', flexDirection: 'column', height: isMobile ? '68vh' : 480 }}>
        {/* 顶部快捷咨询提问气泡 */}
        <div
          style={{
            display: 'flex',
            gap: 6,
            flexWrap: 'wrap',
            paddingBottom: 10,
            marginBottom: 8,
            borderBottom: '1px solid #f1f5f9',
          }}
        >
          {QUICK_PROMPTS.map((item) => (
            <button
              key={item.label}
              onClick={() => handleSend(item.prompt)}
              style={{
                border: '1px solid #e2e8f0',
                background: '#f8fafc',
                borderRadius: 14,
                padding: '4px 10px',
                fontSize: 12,
                color: '#334155',
                cursor: 'pointer',
                transition: 'all 0.2s',
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.borderColor = '#93c5fd'
                e.currentTarget.style.background = '#eff6ff'
                e.currentTarget.style.color = '#1d4ed8'
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.borderColor = '#e2e8f0'
                e.currentTarget.style.background = '#f8fafc'
                e.currentTarget.style.color = '#334155'
              }}
            >
              {item.label}
            </button>
          ))}
        </div>

        {/* 聊天消息流区域 */}
        <div
          style={{
            flex: 1,
            overflowY: 'auto',
            paddingRight: 4,
            display: 'flex',
            flexDirection: 'column',
            gap: 12,
          }}
        >
          {messages.map((msg) => {
            const isUser = msg.sender === 'user'
            return (
              <div
                key={msg.id}
                style={{
                  display: 'flex',
                  flexDirection: isUser ? 'row-reverse' : 'row',
                  alignItems: 'flex-start',
                  gap: 8,
                }}
              >
                <Avatar
                  size={32}
                  icon={isUser ? <UserOutlined /> : <CustomerServiceOutlined />}
                  style={{
                    background: isUser ? '#2563eb' : '#0284c7',
                    flexShrink: 0,
                    marginTop: 2,
                  }}
                />
                <div
                  style={{
                    maxWidth: isMobile ? '80%' : '76%',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: isUser ? 'flex-end' : 'flex-start',
                  }}
                >
                  <div
                    style={{
                      padding: '9px 13px',
                      borderRadius: isUser ? '14px 4px 14px 14px' : '4px 14px 14px 14px',
                      background: isUser ? 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)' : '#f8fafc',
                      color: isUser ? '#ffffff' : '#1e293b',
                      border: isUser ? 'none' : '1px solid #e2e8f0',
                      fontSize: 13,
                      lineHeight: 1.55,
                      whiteSpace: 'pre-wrap',
                      wordBreak: 'break-word',
                      boxShadow: '0 1px 2px rgba(0,0,0,0.03)',
                    }}
                  >
                    {msg.text}
                  </div>
                  <span style={{ fontSize: 10, color: '#94a3b8', marginTop: 3, padding: '0 2px' }}>
                    {msg.time}
                  </span>
                </div>
              </div>
            )
          })}

          {/* 客服打字状态提示 */}
          {typing && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <Avatar
                size={32}
                icon={<CustomerServiceOutlined />}
                style={{ background: '#0284c7', flexShrink: 0 }}
              />
              <div
                style={{
                  padding: '6px 12px',
                  borderRadius: '4px 14px 14px 14px',
                  background: '#f8fafc',
                  border: '1px solid #e2e8f0',
                  color: '#64748b',
                  fontSize: 12,
                  display: 'flex',
                  alignItems: 'center',
                  gap: 6,
                }}
              >
                <span style={{ display: 'inline-block', width: 6, height: 6, borderRadius: '50%', background: '#0284c7', animation: 'pulse 1s infinite' }} />
                客服正在输入中...
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* 底部输入框 */}
        <div style={{ paddingTop: 10, borderTop: '1px solid #f1f5f9' }}>
          <Space orientation="horizontal" style={{ width: '100%' }}>
            <Input
              ref={inputRef}
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onPressEnter={(e) => {
                if (!e.shiftKey) {
                  e.preventDefault()
                  handleSend()
                }
              }}
              placeholder="输入您的问题，按 Enter 发送..."
              maxLength={300}
              style={{
                borderRadius: 8,
                fontSize: 13,
                width: isMobile ? 220 : 390,
              }}
            />
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={() => handleSend()}
              disabled={!inputValue.trim()}
              style={{ borderRadius: 8 }}
            >
              发送
            </Button>
          </Space>
          <div style={{ marginTop: 6, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Text type="secondary" style={{ fontSize: 11 }}>
              💡 7x24h 智能在线解答，人工技术专员即刻跟进
            </Text>
            <Button type="link" size="small" onClick={onClose} style={{ fontSize: 11, padding: 0 }}>
              关闭窗口
            </Button>
          </div>
        </div>
      </div>
    </Modal>
  )
}
