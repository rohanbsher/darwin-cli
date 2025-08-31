# 🧬 Darwin - The Terminal Assistant for Developers Who Forget Commands

> "I had Notes full of terminal commands I couldn't remember. My friends knew this stuff by heart, but I didn't. So I built Darwin."

## The Problem

You know that feeling when you need to:
- Check what's using port 3000 (was it `lsof -i :3000` or `netstat -an | grep 3000`?)
- Kill a process on a port (something with `kill` and `lsof -t`... or was it `fuser`?)
- Clean up disk space (Docker commands, npm cache, what else?)
- Fix a crashed server (where do you even start?)

You end up with:
- 📝 Notes app full of commands you copy-paste
- 🔍 20 Stack Overflow tabs open
- ⏰ 30 minutes wasted googling the same things
- 😤 Feeling like you're not a "real" developer

## The Solution

**Just tell Darwin what you want in plain English:**

```bash
darwin "my server is down"
# Darwin diagnoses the issue, finds nginx crashed, offers to restart it

darwin "what's using port 3000"  
# Darwin shows you the process and offers to kill it

darwin "clean my system"
# Darwin finds 16GB of junk and removes it safely

darwin "show git changes"
# Darwin shows status, diff, and recent commits in one view
```

## Install in 30 Seconds

```bash
curl -sSL https://raw.githubusercontent.com/rohanbsher/darwin-cli/main/install_darwin.sh | bash
```

Or manually:
```bash
git clone https://github.com/rohanbsher/darwin-cli.git
cd darwin-cli
./install_darwin.sh
```

## What Darwin Does

### 🚨 Emergency Response
When you say **"my server is down"**, Darwin:
1. Checks web servers (nginx, Apache, Node)
2. Tests database connections
3. Analyzes disk space and memory
4. Identifies the root cause
5. Offers to fix it automatically

### 🧹 System Cleanup
When you say **"clean my system"**, Darwin:
- Removes Docker waste (unused images, containers)
- Cleans old node_modules from abandoned projects
- Clears package manager caches
- Empties trash and temp files
- Usually frees 10-20GB

### 💻 Developer Commands
Stop googling these:
- `darwin "check port 3000"` - See what's using a port
- `darwin "kill port 3000"` - Kill the process
- `darwin "git status"` - Full status with changes and recent commits
- `darwin "large files"` - Find space hogs
- `darwin "show logs"` - Recent system/app logs

## Real Examples That Save Time

```bash
# Monday morning, your app won't start
$ darwin "port 3000 is being used"
🔍 Checking port 3000...
✅ Port 3000 is in use:
node 42847 (started 3 days ago)
Kill it? [Y/n]: y
✅ Killed! Port 3000 is now free

# Disk full warning
$ darwin "I'm out of disk space"
🧹 Scanning...
💾 Found 18GB to reclaim:
  • Docker cleanup: 12GB
  • Old node_modules: 4GB
  • Caches: 2GB
Clean it? [Y/n]: y
✅ Freed 18GB!

# Production emergency
$ darwin "my website is not working"
🚨 Emergency Mode - Diagnosing...
🔴 ROOT CAUSE: nginx crashed (out of memory)
💡 Recommended: Restart nginx
Fix it? [Y/n]: y
✅ nginx restarted - website is back online!
```

## Why I Built This

I'm a developer who couldn't remember terminal commands. I had:
- Apple Notes with hundreds of command snippets
- Bookmarks to "useful Linux commands" articles
- That feeling of being an imposter every time I googled `how to kill process on port`

My friends would just type these commands from memory. I'd spend 10 minutes finding the right Stack Overflow answer.

**Darwin is for developers like me** - we know what we want to do, we just can't remember the exact incantation.

## The Philosophy

1. **Describe problems, not commands** - Say "my server is down" not "systemctl status nginx"
2. **Safe by default** - Darwin won't delete your files or break your system
3. **Fast** - Every command responds in <50ms
4. **Works offline** - No API keys, no cloud, no tracking

## Current Status

Darwin v1.0 covers the commands I use daily:
- Emergency debugging (server down, app crashed)
- System cleanup (disk full, remove junk)
- Port management (check/kill processes)
- Git status and changes
- File searching

**It's not complete**, but it solves real problems I face every day.

## Coming Next

Based on what I need:
- [ ] Database backup/restore commands
- [ ] Docker compose workflows  
- [ ] SSH connection management
- [ ] Performance profiling
- [ ] Log analysis

## Contributing

If you're like me and have Notes full of commands, add them to Darwin!

1. Fork the repo
2. Add your commonly-googled commands
3. Submit a PR

Or just tell me what you keep forgetting: [create an issue](https://github.com/rohanbsher/darwin-cli/issues)

## The Dream

One day, nobody will need to memorize terminal commands. We'll just describe what we want, and it'll happen.

Until then, there's Darwin.

---

**Built by a developer who googles terminal commands, for developers who shouldn't have to.**

*If Darwin saves you time, [⭐ star it on GitHub](https://github.com/rohanbsher/darwin-cli). It helps other developers find it.*

## License

MIT - Use it, modify it, share it. Just help fellow developers waste less time.

---

*"I don't memorize commands anymore. I just use Darwin."* - Me, finally