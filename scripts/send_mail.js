#!/usr/bin/env node
/* 📌 个股深度研究视频 — 邮箱发送模板 */
const nodemailer = require('/home/ddx/.openclaw/workspace/node_modules/nodemailer');
const fs = require('fs');

const [pptPath, videoPath, stockName] = process.argv.slice(2);
if (!pptPath || !videoPath) {
  console.error('用法: node send_mail.js <ppt路径> <视频路径> [股票名]');
  process.exit(1);
}

const transporter = nodemailer.createTransport({
  host: 'smtp.qq.com', port: 465, secure: true,
  auth: { user: '1628354330@qq.com', pass: 'hqfvuyenniwjdcgi' }
});

transporter.sendMail({
  from: '1628354330@qq.com',
  to: '1628354330@qq.com',
  subject: `🛰️ 个股深度研究 · ${stockName || '个股'} · 视频+PPT`,
  html: `<p>个股深度研究报告已生成</p><p>PPT + 视频两件套</p><p>${new Date().toLocaleString('zh-CN')}</p>`,
  attachments: [
    { filename: pptPath.split('/').pop(), path: pptPath },
    { filename: videoPath.split('/').pop(), path: videoPath }
  ]
}).then(info => {
  console.log('✅ 邮件已发送');
}).catch(e => {
  console.error('❌', e.message);
});
